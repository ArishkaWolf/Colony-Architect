from __future__ import annotations

import itertools


class Task:
    _ids = itertools.count(1)

    def __init__(self, kind, target, priority=5, building=None, payload=None, work=3.0):
        self.id = next(Task._ids)
        self.kind = kind
        self.target = target
        self.priority = priority
        self.building = building
        self.payload = payload or {}
        self.work = work
        self.progress = 0.0
        self.assigned_to = None

    @property
    def done(self):
        return self.progress >= self.work

    def score_for(self, colonist):
        distance = abs(colonist.x - self.target[0]) + abs(colonist.y - self.target[1])
        return self.priority * 100 - distance * 3

    def to_dict(self):
        return {
            "kind": self.kind,
            "target": self.target,
            "priority": self.priority,
            "payload": self.payload,
            "work": self.work,
            "progress": self.progress,
        }


class TaskManager:
    def __init__(self):
        self.tasks = []

    def add(self, task):
        self.tasks.append(task)
        return task

    def remove_done(self):
        self.tasks = [t for t in self.tasks if not t.done]

    def has_task_for_building(self, building, kind):
        return any(t.kind == kind and t.building is building for t in self.tasks)

    def best_task_for(self, colonist):
        available = [t for t in self.tasks if t.assigned_to in (None, colonist.name)]
        if not available:
            return None
        task = max(available, key=lambda t: t.score_for(colonist))
        task.assigned_to = colonist.name
        return task

    def clear_assignments_for(self, colonist):
        for task in self.tasks:
            if task.assigned_to == colonist.name:
                task.assigned_to = None
