from __future__ import annotations

import random

from .tasks import Task


class EventManager:
    def __init__(self):
        self.timer = 12
        self.log = ["Колония пробуждена. Постройте устойчивую базу."]

    def add(self, message):
        self.log.insert(0, message)
        self.log = self.log[:8]

    def update(self, world, dt):
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = random.uniform(18, 35)
        roll = random.random()
        if roll < 0.28 and world.buildings:
            building = random.choice(world.buildings)
            building.broken = True
            building.damage(random.uniform(12, 28))
            world.task_manager.add(Task("repair", building.center_cell, 8, building=building, work=4))
            self.add(f"Поломка: {building.name}.")
        elif roll < 0.43 and world.buildings:
            building = random.choice(world.buildings)
            building.on_fire = True
            building.damage(18)
            world.task_manager.add(Task("repair", building.center_cell, 10, building=building, work=5))
            self.add(f"Пожар в модуле: {building.name}.")
        elif roll < 0.61 and world.colonists:
            colonist = random.choice(world.colonists)
            colonist.health = max(15, colonist.health - 24)
            world.task_manager.add(Task("heal", (colonist.x, colonist.y), 9, payload={"colonist": colonist.name}, work=4))
            self.add(f"Болезнь: {colonist.name} нуждается в лечении.")
        elif world.resources.low_resources():
            low = ", ".join(world.resources.low_resources())
            self.add(f"Нехватка ресурсов: {low}.")
        else:
            self.add("Тихая смена: системы работают штатно.")
