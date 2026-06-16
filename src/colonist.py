from __future__ import annotations

import math
import random
import pygame

from .constants import TILE_SIZE, TASK_COLORS, TEXT
from .tasks import Task


class Colonist:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.px = x * TILE_SIZE + TILE_SIZE // 2
        self.py = y * TILE_SIZE + TILE_SIZE // 2
        self.hunger = 90.0
        self.energy = 90.0
        self.mood = 80.0
        self.health = 100.0
        self.efficiency = 1.0
        self.task = None
        self.path = []
        self.work_timer = 0.0
        self.anim = random.random() * 10

    def needs_task(self, world):
        if self.health < 45:
            medbay = world.find_building("medbay")
            if medbay:
                return Task("heal", medbay.center_cell, 11, payload={"colonist": self.name}, work=3.5)
        if self.energy < 25:
            hab = world.find_building("hab")
            if hab:
                return Task("rest", hab.center_cell, 10, payload={"colonist": self.name}, work=4.0)
        return None

    def assign(self, task, world):
        self.task = task
        work_spot = self.find_work_spot(world, task.target)
        self.path = world.tilemap.pathfind((self.x, self.y), work_spot, world.buildings)
        if not self.path and (self.x, self.y) != work_spot:
            task.assigned_to = None
            self.task = None

    def find_work_spot(self, world, target):
        if world.tilemap.is_walkable(*target, world.buildings):
            return target
        candidates = []
        for radius in range(1, 5):
            for y in range(target[1] - radius, target[1] + radius + 1):
                for x in range(target[0] - radius, target[0] + radius + 1):
                    if abs(x - target[0]) + abs(y - target[1]) <= radius and world.tilemap.is_walkable(x, y, world.buildings):
                        candidates.append((x, y))
            if candidates:
                return min(candidates, key=lambda c: abs(c[0] - self.x) + abs(c[1] - self.y))
        return target

    def update(self, world, dt):
        self.anim += dt * 8
        if self.task is None:
            personal = self.needs_task(world)
            if personal:
                world.task_manager.add(personal)
            task = world.task_manager.best_task_for(self)
            if task:
                self.assign(task, world)
        if self.task is None:
            self.wander(world)
            return
        if self.path:
            self.move(dt)
        else:
            self.work(world, dt)

    def wander(self, world):
        if random.random() < 0.01:
            options = list(world.tilemap.neighbors(self.x, self.y, world.buildings))
            if options:
                self.path = [random.choice(options)]

    def move(self, dt):
        target = self.path[0]
        tx = target[0] * TILE_SIZE + TILE_SIZE // 2
        ty = target[1] * TILE_SIZE + TILE_SIZE // 2
        speed = 72 * self.efficiency
        dx, dy = tx - self.px, ty - self.py
        dist = math.hypot(dx, dy)
        if dist < 3:
            self.x, self.y = target
            self.px, self.py = tx, ty
            self.path.pop(0)
            return
        self.px += dx / dist * speed * dt
        self.py += dy / dist * speed * dt

    def work(self, world, dt):
        task = self.task
        task.progress += dt * self.efficiency
        self.energy = max(0, self.energy - 1.2 * dt)
        if not task.done:
            return
        if task.kind == "build" and task.building:
            task.building.progress = 100
            task.building.complete = True
            world.events.add(f"Построено: {task.building.name}.")
            world.spawn_particles(task.building.center_cell, (69, 201, 216), 18)
        elif task.kind == "repair" and task.building:
            task.building.repair(45)
            world.events.add(f"Ремонт завершён: {task.building.name}.")
            world.spawn_particles(task.building.center_cell, (255, 190, 82), 14)
        elif task.kind == "mine":
            gained = world.tilemap.mine(*task.payload.get("mine_cell", task.target))
            for key, value in gained.items():
                world.resources.add(key, value)
            world.events.add("Добыча завершена.")
            world.spawn_particles(task.target, (145, 120, 96), 12)
        elif task.kind == "heal":
            self.health = min(100, self.health + 45)
            self.mood = min(100, self.mood + 8)
            world.events.add(f"{self.name} прошёл лечение.")
        elif task.kind == "rest":
            self.energy = min(100, self.energy + 60)
            self.mood = min(100, self.mood + 12)
        elif task.kind == "haul":
            for key, value in task.payload.items():
                world.resources.add(key, value)
        world.task_manager.remove_done()
        self.task = None
        self.work_timer = 0

    def draw(self, surface, font, selected=False):
        bob = math.sin(self.anim) * 2
        color = (230, 238, 245) if self.health > 45 else (238, 83, 80)
        pygame.draw.circle(surface, (7, 11, 16), (int(self.px), int(self.py + bob)), 10)
        pygame.draw.circle(surface, color, (int(self.px), int(self.py + bob)), 8)
        pygame.draw.rect(surface, (36, 52, 67), (self.px - 5, self.py + 6 + bob, 10, 5), border_radius=2)
        if self.task:
            pygame.draw.circle(surface, TASK_COLORS.get(self.task.kind, TEXT), (int(self.px + 8), int(self.py - 8 + bob)), 4)
        if selected:
            pygame.draw.circle(surface, (255, 255, 255), (int(self.px), int(self.py + bob)), 12, 2)
        label = font.render(self.name[:3], True, TEXT)
        surface.blit(label, (self.px - label.get_width() // 2, self.py - 25 + bob))

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "hunger": self.hunger,
            "energy": self.energy,
            "mood": self.mood,
            "health": self.health,
        }

    @classmethod
    def from_dict(cls, data):
        obj = cls(data["name"], data["x"], data["y"])
        obj.hunger = data.get("hunger", 90)
        obj.energy = data.get("energy", 90)
        obj.mood = data.get("mood", 80)
        obj.health = data.get("health", 100)
        return obj
