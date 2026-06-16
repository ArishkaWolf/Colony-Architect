from __future__ import annotations


class NeedsSystem:
    def update(self, colonists, resources, dt):
        for colonist in colonists:
            colonist.hunger = max(0, colonist.hunger - 1.1 * dt)
            colonist.energy = max(0, colonist.energy - 0.75 * dt)
            colonist.mood = max(0, colonist.mood - 0.18 * dt)
            resources.consume("oxygen", 0.035 * dt)
            if colonist.hunger < 45:
                eaten = resources.consume("food", 0.08 * dt)
                colonist.hunger = min(100, colonist.hunger + eaten * 60)
            if colonist.hunger <= 5 or resources.resources["oxygen"] <= 1:
                colonist.health = max(0, colonist.health - 1.4 * dt)
                colonist.mood = max(0, colonist.mood - 0.9 * dt)
            colonist.efficiency = max(0.25, (colonist.hunger + colonist.energy + colonist.mood + colonist.health) / 400)


class PowerSystem:
    def update(self, buildings, resources, dt):
        produced = 0
        consumed = 0
        for building in buildings:
            for key, value in building.production().items():
                resources.add(key, value * dt)
                if key == "energy":
                    produced += value * dt
            for key, value in building.maintenance().items():
                taken = resources.consume(key, value * dt)
                if key == "energy":
                    consumed += taken
                if taken < value * dt * 0.5:
                    building.damage(1.5 * dt)
        return produced, consumed
