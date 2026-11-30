from __future__ import annotations

from enum import Enum

__all__ = [
    "BASE_DELAY_MS",
    "CELL_SIZE",
    "COLORS",
    "GRID_HEIGHT",
    "GRID_WIDTH",
    "MIN_DELAY_MS",
    "SPEED_STEP_MS",
    "Direction",
    "GameState",
]

GRID_WIDTH = 20
GRID_HEIGHT = 20
CELL_SIZE = 26
BASE_DELAY_MS = 140
MIN_DELAY_MS = 65
SPEED_STEP_MS = 4

COLORS: dict[str, str] = {
    "bg": "#181825",
    "grid": "#242438",
    "head": "#a6e3a1",
    "body": "#40a02b",
    "food": "#f38ba8",
    "bonus": "#f9e2af",
    "text": "#cdd6f4",
    "overlay": "#11111b",
}


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def is_opposite(self, other: Direction) -> bool:
        dx1, dy1 = self.value
        dx2, dy2 = other.value
        return dx1 == -dx2 and dy1 == -dy2


class GameState(Enum):
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"
