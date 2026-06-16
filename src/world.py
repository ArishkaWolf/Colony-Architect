from __future__ import annotations

import random
import pygame

from .building import Building
from .colonist import Colonist
from .constants import BUILDING_DEFS, MAP_HEIGHT, MAP_WIDTH, TILE_SIZE
from .events import EventManager
from .resources import ResourceManager
from .systems import NeedsSystem, PowerSystem
from .tasks import Task, TaskManager
from .tilemap import TileMap


class Particle:
    def __init__(self, cell, color):
        self.x = cell[0] * TILE_SIZE + TILE_SIZE // 2
        self.y = cell[1] * TILE_SIZE + TILE_SIZE // 2
        self.vx = random.uniform(-34, 34)
        self.vy = random.uniform(-45, 16)
        self.life = random.uniform(0.45, 1.0)
        self.color = color

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 42 * dt

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, int(self.life * 4)))


class World:
    def __init__(self):
        self.tilemap = TileMap()
        self.resources = ResourceManager()
        self.task_manager = TaskManager()
        self.needs = NeedsSystem()
        self.power = PowerSystem()
        self.events = EventManager()
        self.buildings = [
            Building("storage", 8, 7, True),
            Building("generator", 11, 7, True),
            Building("hab", 14, 7, True),
        ]
        self.colonists = [
            Colonist("Ира", 7, 9),
            Colonist("Ник", 9, 10),
            Colonist("Лея", 11, 10),
            Colonist("Макс", 13, 9),
        ]
        self.particles = []
        self.selected_building = None
        self.selected_colonist = None
        self.day = 1
        self.time = 8.0
        self.last_power = (0, 0)
        self.recalculate_storage()

    def update(self, dt):
        self.time += dt * 0.08
        if self.time >= 24:
            self.time -= 24
            self.day += 1
        self.recalculate_storage()
        self.last_power = self.power.update(self.buildings, self.resources, dt)
        self.needs.update(self.colonists, self.resources, dt)
        self.auto_tasks()
        for colonist in self.colonists:
            colonist.update(self, dt)
        self.events.update(self, dt)
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

    def recalculate_storage(self):
        self.resources.extra_capacity = sum(80 * b.level for b in self.buildings if b.kind == "storage" and b.complete)

    def auto_tasks(self):
        for building in self.buildings:
            if not building.complete and not self.task_manager.has_task_for_building(building, "build"):
                self.task_manager.add(Task("build", building.center_cell, 7, building=building, work=5))
            if (building.broken or building.on_fire or building.health < 55) and not self.task_manager.has_task_for_building(building, "repair"):
                self.task_manager.add(Task("repair", building.center_cell, 9, building=building, work=4))
        if self.resources.resources["metal"] < 45:
            self.add_mine_task("ore", 6)
        if self.resources.resources["water"] < 25:
            self.add_mine_task("ice", 6)

    def add_mine_task(self, preferred, priority):
        existing = [t for t in self.task_manager.tasks if t.kind == "mine"]
        if len(existing) > 4:
            return
        candidates = []
        for y, row in enumerate(self.tilemap.tiles):
            for x, tile in enumerate(row):
                if tile == preferred:
                    candidates.append((x, y))
        if not candidates:
            for y, row in enumerate(self.tilemap.tiles):
                for x, tile in enumerate(row):
                    if tile in {"rock", "ore", "ice"}:
                        candidates.append((x, y))
        if candidates:
            target = min(candidates, key=lambda c: abs(c[0] - 10) + abs(c[1] - 10))
            self.task_manager.add(Task("mine", target, priority, work=3.5))

    def find_building(self, kind):
        for building in self.buildings:
            if building.kind == kind and building.complete and not building.broken:
                return building
        return None

    def can_place(self, kind, x, y):
        w, h = BUILDING_DEFS[kind]["size"]
        if x < 0 or y < 0 or x + w > MAP_WIDTH or y + h > MAP_HEIGHT:
            return False
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if not self.tilemap.is_floor(xx, yy):
                    return False
        rect = pygame.Rect(x, y, w, h)
        return not any(rect.colliderect(b.rect) for b in self.buildings)

    def place_building(self, kind, x, y):
        cost = BUILDING_DEFS[kind]["cost"]
        if not self.can_place(kind, x, y):
            self.events.add("Нельзя строить здесь.")
            return False
        if not self.resources.spend(cost):
            self.events.add("Недостаточно ресурсов для строительства.")
            return False
        building = Building(kind, x, y, False)
        self.buildings.append(building)
        self.task_manager.add(Task("build", building.center_cell, 7, building=building, work=5))
        self.events.add(f"Проект размещён: {building.name}.")
        return True

    def upgrade_selected(self):
        building = self.selected_building
        if not building or not building.complete:
            return
        if self.resources.spend(building.upgrade_cost()):
            building.upgrade()
            self.events.add(f"Улучшено: {building.name} до L{building.level}.")
            self.spawn_particles(building.center_cell, (163, 110, 228), 18)
        else:
            self.events.add("Недостаточно ресурсов для улучшения.")

    def select_at(self, gx, gy):
        self.selected_building = None
        self.selected_colonist = None
        for building in reversed(self.buildings):
            if building.rect.collidepoint(gx, gy):
                self.selected_building = building
                return
        for colonist in self.colonists:
            if (colonist.x, colonist.y) == (gx, gy):
                self.selected_colonist = colonist
                return

    def manual_mine(self, gx, gy):
        if self.tilemap.is_mineable(gx, gy):
            self.task_manager.add(Task("mine", (gx, gy), 5, work=3.5))
            self.events.add("Задача добычи добавлена.")

    def spawn_particles(self, cell, color, count):
        for _ in range(count):
            self.particles.append(Particle(cell, color))

    def status(self):
        complete = [b for b in self.buildings if b.complete]
        sustainable = (
            len(complete) >= 12
            and all(v > 55 for v in self.resources.resources.values())
            and all(c.health > 65 and c.mood > 45 for c in self.colonists)
        )
        failed = any(c.health <= 0 for c in self.colonists) or self.resources.resources["oxygen"] <= 0
        return sustainable, failed

    def draw(self, surface, font, camera=(0, 0), hover=None):
        self.tilemap.draw(surface, camera, hover)
        for building in self.buildings:
            building.draw(surface, font, camera, building is self.selected_building)
        for colonist in self.colonists:
            colonist.draw(surface, font, colonist is self.selected_colonist)
        for particle in self.particles:
            particle.draw(surface)

    def to_dict(self):
        return {
            "tilemap": self.tilemap.to_dict(),
            "resources": self.resources.to_dict(),
            "buildings": [b.to_dict() for b in self.buildings],
            "colonists": [c.to_dict() for c in self.colonists],
            "day": self.day,
            "time": self.time,
            "events": self.events.log,
        }

    def from_dict(self, data):
        self.tilemap.from_dict(data.get("tilemap", {}))
        self.resources.from_dict(data.get("resources", {}))
        self.buildings = [Building.from_dict(item) for item in data.get("buildings", [])]
        self.colonists = [Colonist.from_dict(item) for item in data.get("colonists", [])]
        self.day = data.get("day", 1)
        self.time = data.get("time", 8.0)
        self.events.log = data.get("events", self.events.log)
        self.recalculate_storage()
