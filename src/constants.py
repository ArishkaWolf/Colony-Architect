import pygame

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 760
FPS = 60
TILE_SIZE = 32
MAP_WIDTH = 34
MAP_HEIGHT = 20
SIDEBAR_WIDTH = 192
BOTTOM_BAR_HEIGHT = 124
AUTOSAVE_SECONDS = 30

BG = (8, 12, 20)
PANEL = (18, 26, 38)
PANEL_2 = (25, 37, 52)
TEXT = (224, 238, 245)
MUTED = (128, 153, 166)
ACCENT = (69, 201, 216)
WARN = (255, 190, 82)
DANGER = (238, 83, 80)
GOOD = (103, 210, 135)
GRID = (39, 52, 66)
ROCK = (34, 32, 43)
FLOOR = (33, 44, 55)

RESOURCE_COLORS = {
    "food": (106, 214, 119),
    "metal": (184, 192, 205),
    "energy": (251, 214, 80),
    "oxygen": (95, 210, 255),
    "water": (77, 144, 247),
}

BUILDING_DEFS = {
    "hab": {
        "name": "Жилой модуль",
        "cost": {"metal": 25, "energy": 2},
        "size": (2, 2),
        "color": (77, 151, 208),
        "maintenance": {"energy": 1, "oxygen": 0.25},
        "production": {},
        "capacity": 2,
    },
    "generator": {
        "name": "Генератор",
        "cost": {"metal": 35},
        "size": (2, 2),
        "color": (238, 178, 65),
        "maintenance": {},
        "production": {"energy": 9},
        "capacity": 0,
    },
    "farm": {
        "name": "Ферма еды",
        "cost": {"metal": 30, "water": 8, "energy": 3},
        "size": (3, 2),
        "color": (89, 184, 101),
        "maintenance": {"energy": 2, "water": 0.35},
        "production": {"food": 2.1, "oxygen": 0.25},
        "capacity": 0,
    },
    "oxygen": {
        "name": "Кислородная станция",
        "cost": {"metal": 30, "energy": 4},
        "size": (2, 2),
        "color": (85, 205, 230),
        "maintenance": {"energy": 2, "water": 0.2},
        "production": {"oxygen": 5.5},
        "capacity": 0,
    },
    "storage": {
        "name": "Склад",
        "cost": {"metal": 22},
        "size": (2, 2),
        "color": (151, 156, 171),
        "maintenance": {"energy": 0.3},
        "production": {},
        "capacity": 80,
    },
    "medbay": {
        "name": "Медпункт",
        "cost": {"metal": 38, "energy": 4, "water": 5},
        "size": (2, 2),
        "color": (225, 95, 105),
        "maintenance": {"energy": 2, "oxygen": 0.35},
        "production": {},
        "capacity": 0,
    },
    "lab": {
        "name": "Лаборатория",
        "cost": {"metal": 45, "energy": 6},
        "size": (3, 2),
        "color": (163, 110, 228),
        "maintenance": {"energy": 3},
        "production": {},
        "capacity": 0,
    },
    "door": {
        "name": "Защитная дверь",
        "cost": {"metal": 18, "energy": 1},
        "size": (1, 2),
        "color": (95, 111, 124),
        "maintenance": {"energy": 0.25},
        "production": {},
        "capacity": 0,
    },
}

BUILD_ORDER = ["hab", "generator", "farm", "oxygen", "storage", "medbay", "lab", "door"]

TASK_COLORS = {
    "build": (69, 201, 216),
    "haul": (184, 192, 205),
    "repair": (255, 190, 82),
    "mine": (145, 120, 96),
    "heal": (238, 83, 80),
    "rest": (103, 210, 135),
}


def rect_from_grid(x, y, camera=(0, 0)):
    return pygame.Rect(x * TILE_SIZE + camera[0], y * TILE_SIZE + camera[1], TILE_SIZE, TILE_SIZE)
