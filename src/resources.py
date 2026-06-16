from __future__ import annotations


class ResourceManager:
    def __init__(self):
        self.resources = {
            "food": 80.0,
            "metal": 140.0,
            "energy": 40.0,
            "oxygen": 90.0,
            "water": 55.0,
        }
        self.base_capacity = 160
        self.extra_capacity = 0

    @property
    def capacity(self):
        return self.base_capacity + self.extra_capacity

    def can_afford(self, cost):
        return all(self.resources.get(k, 0) >= v for k, v in cost.items())

    def spend(self, cost):
        if not self.can_afford(cost):
            return False
        for key, value in cost.items():
            self.resources[key] -= value
        return True

    def add(self, key, amount):
        self.resources[key] = min(self.capacity, self.resources.get(key, 0) + amount)

    def consume(self, key, amount):
        available = self.resources.get(key, 0)
        taken = min(available, amount)
        self.resources[key] = available - taken
        return taken

    def low_resources(self):
        return [k for k, v in self.resources.items() if v < 15]

    def to_dict(self):
        return {"resources": self.resources, "extra_capacity": self.extra_capacity}

    def from_dict(self, data):
        self.resources.update(data.get("resources", {}))
        self.extra_capacity = data.get("extra_capacity", 0)
