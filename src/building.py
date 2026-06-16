from __future__ import annotations

import pygame

from .constants import BUILDING_DEFS, TILE_SIZE, TEXT, WARN


class Building:
    def __init__(self, kind, x, y, complete=False):
        self.kind = kind
        self.x = x
        self.y = y
        self.level = 1
        self.health = 100.0
        self.complete = complete
        self.progress = 100.0 if complete else 0.0
        self.on_fire = False
        self.broken = False
        self._def = BUILDING_DEFS[kind]

    @property
    def name(self):
        return self._def["name"]

    @property
    def size(self):
        return self._def["size"]

    @property
    def rect(self):
        w, h = self.size
        return pygame.Rect(self.x, self.y, w, h)

    @property
    def center_cell(self):
        w, h = self.size
        return self.x + w // 2, self.y + h // 2

    def production(self):
        if not self.complete or self.broken or self.on_fire:
            return {}
        return {k: v * self.level for k, v in self._def["production"].items()}

    def maintenance(self):
        if not self.complete:
            return {}
        return {k: v * (1 + 0.2 * (self.level - 1)) for k, v in self._def["maintenance"].items()}

    def upgrade_cost(self):
        return {"metal": 20 * self.level, "energy": 5 * self.level}

    def upgrade(self):
        self.level += 1
        self.health = 100.0

    def damage(self, amount):
        self.health = max(0, self.health - amount)
        if self.health <= 0:
            self.broken = True

    def repair(self, amount):
        self.health = min(100, self.health + amount)
        if self.health >= 50:
            self.broken = False
        if self.health >= 85:
            self.on_fire = False

    def draw(self, surface, font, camera=(0, 0), selected=False):
        px = self.x * TILE_SIZE + camera[0]
        py = self.y * TILE_SIZE + camera[1]
        w, h = self.size
        rect = pygame.Rect(px, py, w * TILE_SIZE, h * TILE_SIZE)
        color = self._def["color"]
        if not self.complete:
            color = tuple(max(15, c // 2) for c in color)
        pygame.draw.rect(surface, color, rect, border_radius=3)
        pygame.draw.rect(surface, (6, 10, 16), rect, 2, border_radius=3)
        inner = rect.inflate(-8, -8)
        pygame.draw.rect(surface, tuple(min(255, c + 22) for c in color), inner, 1)
        if selected:
            pygame.draw.rect(surface, (255, 255, 255), rect, 3, border_radius=3)
        if not self.complete:
            bar = pygame.Rect(rect.x + 5, rect.bottom - 10, int((rect.w - 10) * self.progress / 100), 5)
            pygame.draw.rect(surface, (18, 26, 38), (rect.x + 5, rect.bottom - 10, rect.w - 10, 5))
            pygame.draw.rect(surface, WARN, bar)
        if self.broken or self.on_fire:
            label = font.render("!", True, (255, 240, 210))
            surface.blit(label, (rect.centerx - 4, rect.y + 4))
        if self.level > 1:
            label = font.render(f"L{self.level}", True, TEXT)
            surface.blit(label, (rect.x + 5, rect.y + 3))

    def to_dict(self):
        return {
            "kind": self.kind,
            "x": self.x,
            "y": self.y,
            "level": self.level,
            "health": self.health,
            "complete": self.complete,
            "progress": self.progress,
            "on_fire": self.on_fire,
            "broken": self.broken,
        }

    @classmethod
    def from_dict(cls, data):
        obj = cls(data["kind"], data["x"], data["y"], data.get("complete", True))
        obj.level = data.get("level", 1)
        obj.health = data.get("health", 100.0)
        obj.progress = data.get("progress", 100.0)
        obj.on_fire = data.get("on_fire", False)
        obj.broken = data.get("broken", False)
        return obj
