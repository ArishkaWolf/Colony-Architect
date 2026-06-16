from __future__ import annotations

import sys
import pygame

from .constants import (
    AUTOSAVE_SECONDS,
    BG,
    BUILD_ORDER,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SIDEBAR_WIDTH,
    TILE_SIZE,
)
from .save_manager import SaveManager
from .ui import UI
from .world import World


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Colony Architect")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 18)
        self.small = pygame.font.SysFont("arial", 14)
        self.big = pygame.font.SysFont("arial", 46, bold=True)
        self.ui = UI(self.font, self.small, self.big)
        self.world = World()
        self.save_manager = SaveManager()
        self.settings = self.save_manager.load_settings()
        self.state = "menu"
        self.paused = False
        self.autosave = AUTOSAVE_SECONDS
        self.hover = None

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000
            self.handle_events()
            if self.state == "play" and not self.paused:
                self.world.update(dt)
                self.autosave -= dt
                if self.autosave <= 0:
                    self.save_manager.save(self.world)
                    self.autosave = AUTOSAVE_SECONDS
                won, lost = self.world.status()
                if won:
                    self.state = "victory"
                elif lost:
                    self.state = "defeat"
            self.draw()

    def handle_events(self):
        self.hover = self.grid_from_mouse()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse(event)

    def handle_key(self, key):
        if self.state == "menu":
            if key == pygame.K_RETURN:
                self.state = "play"
            elif key == pygame.K_l:
                self.save_manager.load(self.world)
                self.state = "play"
            elif key == pygame.K_ESCAPE:
                self.quit()
            return
        if key == pygame.K_ESCAPE:
            if self.state in {"victory", "defeat"}:
                self.state = "menu"
            else:
                self.paused = not self.paused
        if key == pygame.K_F5:
            self.save_manager.save(self.world)
            self.world.events.add("Игра сохранена.")
        if key == pygame.K_F9:
            if self.save_manager.load(self.world):
                self.world.events.add("Сохранение загружено.")
        if key == pygame.K_u:
            self.world.upgrade_selected()
        if key == pygame.K_m and self.hover:
            self.world.manual_mine(*self.hover)
        for idx, kind in enumerate(BUILD_ORDER, start=1):
            if key == getattr(pygame, f"K_{idx}"):
                self.ui.selected_build_kind = kind

    def handle_mouse(self, event):
        if self.state != "play":
            return
        if event.button == 3:
            self.ui.selected_build_kind = None
            return
        if event.button != 1:
            return
        mx, my = event.pos
        for kind, rect in self.ui.build_buttons.items():
            if rect.collidepoint(mx, my):
                self.ui.selected_build_kind = kind
                return
        grid = self.grid_from_mouse()
        if not grid:
            return
        if self.ui.selected_build_kind:
            self.world.place_building(self.ui.selected_build_kind, *grid)
        else:
            self.world.select_at(*grid)

    def grid_from_mouse(self):
        mx, my = pygame.mouse.get_pos()
        if mx >= SCREEN_WIDTH - SIDEBAR_WIDTH or my < 54 or my >= SCREEN_HEIGHT - 124:
            return None
        return mx // TILE_SIZE, my // TILE_SIZE

    def draw(self):
        self.screen.fill(BG)
        if self.state == "menu":
            self.draw_menu()
        else:
            self.world.draw(self.screen, self.small, hover=self.hover)
            self.ui.draw_hud(self.screen, self.world)
            self.ui.draw_build_panel(self.screen)
            self.ui.draw_info_panel(self.screen, self.world)
            if self.paused:
                self.ui.draw_overlay(self.screen, "Пауза", ["Esc - продолжить", "F5 - сохранить", "F9 - загрузить"])
            if self.state == "victory":
                self.ui.draw_overlay(self.screen, "Колония устойчива", ["Цель достигнута: ресурсы, здоровье и инфраструктура стабильны.", "Esc - в меню"])
            if self.state == "defeat":
                self.ui.draw_overlay(self.screen, "Колония потеряна", ["Критическая нехватка кислорода или гибель жителя.", "Esc - в меню"])
        pygame.display.flip()

    def draw_menu(self):
        self.ui.text(self.screen, "Colony Architect", (420, 170), (69, 201, 216), self.big)
        lines = [
            "Подземный colony simulator / city-builder на Pygame",
            "Enter - новая игра",
            "L - загрузить сохранение",
            "Esc - выход",
            "Стройте модули, добывайте ресурсы и удерживайте колонию живой.",
        ]
        y = 260
        for line in lines:
            self.ui.text(self.screen, line, (420, y))
            y += 36
        for i in range(18):
            pygame.draw.rect(self.screen, (18 + i * 3, 34 + i * 2, 48 + i), (90 + i * 42, 560 - i * 4, 34, 80 + i * 3), border_radius=3)

    def quit(self):
        self.save_manager.save_settings(self.settings)
        pygame.quit()
        sys.exit()
