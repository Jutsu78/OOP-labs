from config import (
    BASE_DELAY_MS,
    GRID_HEIGHT,
    GRID_WIDTH,
    MIN_DELAY_MS,
    SPEED_STEP_MS,
    Direction,
    GameState,
)
from entities import BonusFood, Food, GameObject, Snake
from score_manager import ScoreManager

__all__ = ["GameEngine"]


class GameEngine:
    def __init__(self) -> None:
        self._score_manager = ScoreManager()
        self._snake = Snake()
        self._food: Food | None = None
        self._bonus_food: BonusFood | None = None
        self._state = GameState.RUNNING
        self._eaten_count = 0
        self.reset()

    @property
    def state(self) -> GameState:
        return self._state

    @property
    def score(self) -> int:
        return self._score_manager.score

    @property
    def high_score(self) -> int:
        return self._score_manager.high_score

    @property
    def delay_ms(self) -> int:
        return max(MIN_DELAY_MS, BASE_DELAY_MS - self._eaten_count * SPEED_STEP_MS)

    def reset(self) -> None:
        self._score_manager.reset()
        self._snake = Snake()
        self._bonus_food = None
        self._eaten_count = 0
        self._state = GameState.RUNNING
        self._food = Food.spawn_random(self._snake.occupied)

    def toggle_pause(self) -> None:
        if self._state == GameState.RUNNING:
            self._state = GameState.PAUSED
        elif self._state == GameState.PAUSED:
            self._state = GameState.RUNNING

    def change_direction(self, direction: Direction) -> None:
        if self._state == GameState.RUNNING:
            self._snake.set_direction(direction)

    def update(self) -> None:
        if self._state != GameState.RUNNING:
            return

        hx, hy = self._snake.move()
        out_of_bounds = not (0 <= hx < GRID_WIDTH and 0 <= hy < GRID_HEIGHT)
        if out_of_bounds or self._snake.has_self_collision():
            self._state = GameState.GAME_OVER
            return

        if self._food is not None and (hx, hy) == self._food.position:
            self._score_manager.add(self._food.points)
            self._snake.grow()
            self._eaten_count += 1
            self._spawn_next_food()

        if self._bonus_food is not None:
            if (hx, hy) == self._bonus_food.position:
                self._score_manager.add(self._bonus_food.points)
                self._snake.grow(2)
                self._bonus_food = None
            else:
                self._bonus_food.tick()
                if self._bonus_food.is_expired:
                    self._bonus_food = None

    def get_objects(self) -> list[GameObject]:
        objects: list[GameObject] = []
        if self._food is not None:
            objects.append(self._food)
        if self._bonus_food is not None:
            objects.append(self._bonus_food)
        objects.append(self._snake)
        return objects

    def _spawn_next_food(self) -> None:
        occupied = self._snake.occupied
        if self._bonus_food is not None:
            occupied.add(self._bonus_food.position)
        self._food = Food.spawn_random(occupied)
        if self._food is None:
            self._state = GameState.GAME_OVER
            return
        if self._eaten_count % 5 == 0 and self._bonus_food is None:
            occupied.add(self._food.position)
            self._bonus_food = BonusFood.spawn_random(occupied)
