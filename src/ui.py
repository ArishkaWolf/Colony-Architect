from __future__ import annotations

import pygame

from .constants import (
    ACCENT,
    BOTTOM_BAR_HEIGHT,
    BUILD_ORDER,
    BUILDING_DEFS,
    DANGER,
    GOOD,
    MUTED,
    PANEL,
    PANEL_2,
    RESOURCE_COLORS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SIDEBAR_WIDTH,
    TEXT,
    WARN,
)


class UI:
    def __init__(self, font, small_font, big_font):
        self.font = font
        self.small = small_font
        self.big = big_font
        self.build_buttons = {}
        self.selected_build_kind = None

    def text(self, surface, value, pos, color=TEXT, font=None):
        surface.blit((font or self.font).render(str(value), True, color), pos)

    def button(self, surface, rect, label, active=False):
        color = ACCENT if active else PANEL_2
        pygame.draw.rect(surface, color, rect, border_radius=4)
        pygame.draw.rect(surface, (4, 8, 14), rect, 1, border_radius=4)
        self.text(surface, label, (rect.x + 8, rect.y + 7), TEXT, self.small)

    def draw_hud(self, surface, world):
        pygame.draw.rect(surface, PANEL, (0, 0, SCREEN_WIDTH, 54))
        x = 12
        for key, value in world.resources.resources.items():
            color = RESOURCE_COLORS[key]
            pygame.draw.circle(surface, color, (x + 8, 27), 7)
            self.text(surface, f"{key}: {int(value)}/{world.resources.capacity}", (x + 22, 18), TEXT, self.small)
            x += 168
        produced, consumed = world.last_power
        self.text(surface, f"День {world.day}  {int(world.time):02d}:00", (1020, 17), ACCENT, self.font)
        self.text(surface, f"+{produced:.1f}/-{consumed:.1f} MW", (1136, 18), MUTED, self.small)

    def draw_build_panel(self, surface):
        panel = pygame.Rect(SCREEN_WIDTH - SIDEBAR_WIDTH, 54, SIDEBAR_WIDTH, SCREEN_HEIGHT - 54)
        pygame.draw.rect(surface, PANEL, panel)
        self.text(surface, "Строительство", (panel.x + 14, panel.y + 12), ACCENT)
        self.build_buttons = {}
        y = panel.y + 42
        for idx, kind in enumerate(BUILD_ORDER, start=1):
            data = BUILDING_DEFS[kind]
            rect = pygame.Rect(panel.x + 12, y, SIDEBAR_WIDTH - 24, 42)
            self.button(surface, rect, f"{idx}. {data['name']}", self.selected_build_kind == kind)
            cost = " ".join(f"{k}:{v}" for k, v in data["cost"].items())
            self.text(surface, cost, (rect.x + 8, rect.y + 24), MUTED, self.small)
            self.build_buttons[kind] = rect
            y += 50
        self.text(surface, "M - добыча", (panel.x + 14, y + 10), MUTED, self.small)
        self.text(surface, "U - улучшить", (panel.x + 14, y + 30), MUTED, self.small)
        self.text(surface, "F5/F9 - save/load", (panel.x + 14, y + 50), MUTED, self.small)

    def draw_info_panel(self, surface, world):
        rect = pygame.Rect(0, SCREEN_HEIGHT - BOTTOM_BAR_HEIGHT, SCREEN_WIDTH - SIDEBAR_WIDTH, BOTTOM_BAR_HEIGHT)
        pygame.draw.rect(surface, PANEL, rect)
        x = 14
        if world.selected_colonist:
            c = world.selected_colonist
            self.text(surface, f"Житель: {c.name}", (x, rect.y + 12), ACCENT)
            stats = [("голод", c.hunger), ("усталость", c.energy), ("настроение", c.mood), ("здоровье", c.health)]
            for i, (name, val) in enumerate(stats):
                self.bar(surface, pygame.Rect(x + i * 170, rect.y + 45, 140, 14), val, name)
            self.text(surface, f"Задача: {c.task.kind if c.task else 'нет'}", (x, rect.y + 76), MUTED, self.small)
        elif world.selected_building:
            b = world.selected_building
            self.text(surface, f"Здание: {b.name} L{b.level}", (x, rect.y + 12), ACCENT)
            self.bar(surface, pygame.Rect(x, rect.y + 45, 180, 14), b.health, "прочность")
            self.text(surface, f"Статус: {'строится' if not b.complete else 'пожар' if b.on_fire else 'поломка' if b.broken else 'работает'}", (x, rect.y + 75), MUTED, self.small)
            self.text(surface, f"Улучшение: {b.upgrade_cost()}", (x + 300, rect.y + 45), MUTED, self.small)
        else:
            self.text(surface, "Выберите жителя или здание. Левая кнопка строит/выбирает, правая отменяет режим.", (x, rect.y + 14), MUTED)
            self.text(surface, f"Очередь задач: {len(world.task_manager.tasks)}", (x, rect.y + 46), ACCENT)
        log_x = 650
        self.text(surface, "Журнал", (log_x, rect.y + 12), ACCENT)
        for i, msg in enumerate(world.events.log[:4]):
            self.text(surface, msg, (log_x, rect.y + 36 + i * 19), TEXT if i == 0 else MUTED, self.small)

    def bar(self, surface, rect, value, label):
        pygame.draw.rect(surface, PANEL_2, rect, border_radius=3)
        color = GOOD if value > 55 else WARN if value > 25 else DANGER
        pygame.draw.rect(surface, color, (rect.x, rect.y, int(rect.w * max(0, min(100, value)) / 100), rect.h), border_radius=3)
        self.text(surface, f"{label} {int(value)}", (rect.x, rect.y - 19), MUTED, self.small)

    def draw_overlay(self, surface, title, lines):
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        surface.blit(shade, (0, 0))
        self.text(surface, title, (SCREEN_WIDTH // 2 - 210, 190), ACCENT, self.big)
        y = 260
        for line in lines:
            self.text(surface, line, (SCREEN_WIDTH // 2 - 230, y), TEXT)
            y += 34
