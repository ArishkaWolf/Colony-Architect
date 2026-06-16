from __future__ import annotations

from collections import deque
import random
import pygame

from .constants import FLOOR, GRID, MAP_HEIGHT, MAP_WIDTH, ROCK, TILE_SIZE


class TileMap:
    def __init__(self):
        self.width = MAP_WIDTH
        self.height = MAP_HEIGHT
        self.tiles = [["rock" for _ in range(self.width)] for _ in range(self.height)]
        for y in range(5, 14):
            for x in range(5, 20):
                self.tiles[y][x] = "floor"
        for _ in range(90):
            self.tiles[random.randrange(self.height)][random.randrange(self.width)] = random.choice(["ore", "ice", "rock"])

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_floor(self, x, y):
        return self.in_bounds(x, y) and self.tiles[y][x] == "floor"

    def is_mineable(self, x, y):
        return self.in_bounds(x, y) and self.tiles[y][x] in {"rock", "ore", "ice"}

    def mine(self, x, y):
        tile = self.tiles[y][x]
        self.tiles[y][x] = "floor"
        if tile == "ore":
            return {"metal": 18}
        if tile == "ice":
            return {"water": 10}
        return {"metal": 4}

    def is_walkable(self, x, y, buildings):
        if not self.is_floor(x, y):
            return False
        for b in buildings:
            if b.kind != "door" and b.complete and b.rect.collidepoint(x, y):
                return False
        return True

    def neighbors(self, x, y, buildings):
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if self.is_walkable(nx, ny, buildings):
                yield nx, ny

    def pathfind(self, start, goal, buildings):
        if start == goal:
            return []
        queue = deque([start])
        came_from = {start: None}
        while queue:
            cur = queue.popleft()
            if cur == goal:
                break
            for nxt in self.neighbors(*cur, buildings):
                if nxt not in came_from:
                    came_from[nxt] = cur
                    queue.append(nxt)
        if goal not in came_from:
            return []
        path = []
        cur = goal
        while cur != start:
            path.append(cur)
            cur = came_from[cur]
        path.reverse()
        return path

    def draw(self, surface, camera=(0, 0), hover=None):
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * TILE_SIZE + camera[0], y * TILE_SIZE + camera[1], TILE_SIZE, TILE_SIZE)
                if tile == "floor":
                    color = FLOOR
                elif tile == "ore":
                    color = (63, 58, 72)
                elif tile == "ice":
                    color = (45, 67, 86)
                else:
                    color = ROCK
                pygame.draw.rect(surface, color, rect)
                pygame.draw.rect(surface, GRID, rect, 1)
                if tile in {"ore", "ice"}:
                    pygame.draw.circle(surface, (124, 137, 151), rect.center, 3)
        if hover:
            rect = pygame.Rect(hover[0] * TILE_SIZE + camera[0], hover[1] * TILE_SIZE + camera[1], TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(surface, (255, 255, 255), rect, 2)

    def to_dict(self):
        return {"tiles": self.tiles}

    def from_dict(self, data):
        self.tiles = data.get("tiles", self.tiles)
