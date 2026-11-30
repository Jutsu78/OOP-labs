from __future__ import annotations

import random
import tkinter as tk
from abc import ABC, abstractmethod
from collections import deque
from typing import Self

from config import CELL_SIZE, COLORS, GRID_HEIGHT, GRID_WIDTH, Direction

__all__ = ["BonusFood", "Food", "GameObject", "Point", "Snake"]

Point = tuple[int, int]


class GameObject(ABC):
    @abstractmethod
    def draw(self, canvas: tk.Canvas) -> None:
        pass


class Food(GameObject):
    def __init__(
        self,
        position: Point,
        points: int = 10,
        color: str | None = None,
    ) -> None:
        self._position = position
        self._points = points
        self._color = color or COLORS["food"]

    @property
    def position(self) -> Point:
        return self._position

    @property
    def points(self) -> int:
        return self._points

    @classmethod
    def spawn_random(cls, occupied: set[Point]) -> Self | None:
        free_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        if not free_cells:
            return None
        return cls(random.choice(free_cells))

    def draw(self, canvas: tk.Canvas) -> None:
        x, y = self._position
        pad = 3
        canvas.create_oval(
            x * CELL_SIZE + pad,
            y * CELL_SIZE + pad,
            (x + 1) * CELL_SIZE - pad,
            (y + 1) * CELL_SIZE - pad,
            fill=self._color,
            outline="",
            tags="entity",
        )


class BonusFood(Food):
    def __init__(self, position: Point, ttl_ticks: int = 45) -> None:
        super().__init__(position=position, points=30, color=COLORS["bonus"])
        self._ttl = ttl_ticks

    @property
    def is_expired(self) -> bool:
        return self._ttl <= 0

    def tick(self) -> None:
        self._ttl -= 1

    def draw(self, canvas: tk.Canvas) -> None:
        x, y = self._position
        cx = x * CELL_SIZE + CELL_SIZE // 2
        cy = y * CELL_SIZE + CELL_SIZE // 2
        r = CELL_SIZE // 2 - 2
        canvas.create_polygon(
            cx,
            cy - r,
            cx + r,
            cy,
            cx,
            cy + r,
            cx - r,
            cy,
            fill=self._color,
            outline="#ffffff",
            width=1,
            tags="entity",
        )


class Snake(GameObject):
    def __init__(self) -> None:
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self._segments: deque[Point] = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self._direction: Direction = Direction.RIGHT
        self._next_direction: Direction = Direction.RIGHT
        self._grow_pending: int = 0

    @property
    def head(self) -> Point:
        return self._segments[0]

    @property
    def occupied(self) -> set[Point]:
        return set(self._segments)

    def set_direction(self, direction: Direction) -> None:
        if not direction.is_opposite(self._direction):
            self._next_direction = direction

    def grow(self, amount: int = 1) -> None:
        self._grow_pending += amount

    def move(self) -> Point:
        self._direction = self._next_direction
        dx, dy = self._direction.value
        hx, hy = self._segments[0]
        new_head = (hx + dx, hy + dy)
        self._segments.appendleft(new_head)
        if self._grow_pending > 0:
            self._grow_pending -= 1
        else:
            self._segments.pop()
        return new_head

    def has_self_collision(self) -> bool:
        return len(self._segments) != len(set(self._segments))

    def draw(self, canvas: tk.Canvas) -> None:
        for index, (x, y) in enumerate(self._segments):
            pad = 1 if index == 0 else 2
            color = COLORS["head"] if index == 0 else COLORS["body"]
            canvas.create_rectangle(
                x * CELL_SIZE + pad,
                y * CELL_SIZE + pad,
                (x + 1) * CELL_SIZE - pad,
                (y + 1) * CELL_SIZE - pad,
                fill=color,
                outline="",
                tags="entity",
            )
