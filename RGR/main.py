import tkinter as tk
from functools import partial

from config import CELL_SIZE, COLORS, GRID_HEIGHT, GRID_WIDTH, Direction, GameState
from engine import GameEngine


class SnakeApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("РГР — Гра «Змійка» (Варіант 14)")
        self.resizable(False, False)
        self.configure(bg=COLORS["overlay"])

        self._engine = GameEngine()
        self._after_id: str | None = None

        self._build_ui()
        self._bind_keys()
        self._render()
        self._schedule_tick()

    def _build_ui(self) -> None:
        hud = tk.Frame(self, bg=COLORS["overlay"], padx=10, pady=8)
        hud.pack(fill=tk.X)

        self._score_var = tk.StringVar()
        self._best_var = tk.StringVar()

        tk.Label(
            hud,
            textvariable=self._score_var,
            bg=COLORS["overlay"],
            fg=COLORS["text"],
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            hud,
            textvariable=self._best_var,
            bg=COLORS["overlay"],
            fg=COLORS["bonus"],
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT, padx=(16, 0))

        tk.Button(
            hud,
            text="Заново",
            command=self._restart,
            bg="#313244",
            fg=COLORS["text"],
            relief=tk.FLAT,
            padx=10,
        ).pack(side=tk.RIGHT)

        tk.Button(
            hud,
            text="Пауза",
            command=self._toggle_pause,
            bg="#313244",
            fg=COLORS["text"],
            relief=tk.FLAT,
            padx=10,
        ).pack(side=tk.RIGHT, padx=(0, 6))

        width = GRID_WIDTH * CELL_SIZE
        height = GRID_HEIGHT * CELL_SIZE
        self._canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg=COLORS["bg"],
            highlightthickness=0,
        )
        self._canvas.pack(padx=10, pady=(0, 10))
        self._draw_grid()

    def _draw_grid(self) -> None:
        width = GRID_WIDTH * CELL_SIZE
        height = GRID_HEIGHT * CELL_SIZE
        for x in range(0, width + 1, CELL_SIZE):
            self._canvas.create_line(x, 0, x, height, fill=COLORS["grid"])
        for y in range(0, height + 1, CELL_SIZE):
            self._canvas.create_line(0, y, width, y, fill=COLORS["grid"])

    def _bind_keys(self) -> None:
        key_map = {
            "<Up>": Direction.UP,
            "<Down>": Direction.DOWN,
            "<Left>": Direction.LEFT,
            "<Right>": Direction.RIGHT,
            "<w>": Direction.UP,
            "<s>": Direction.DOWN,
            "<a>": Direction.LEFT,
            "<d>": Direction.RIGHT,
            "<W>": Direction.UP,
            "<S>": Direction.DOWN,
            "<A>": Direction.LEFT,
            "<D>": Direction.RIGHT,
        }
        for key, direction in key_map.items():
            self.bind(key, partial(self._on_direction_key, direction))
        self.bind("<space>", lambda _e: self._toggle_pause())
        self.bind("<r>", lambda _e: self._restart())
        self.bind("<R>", lambda _e: self._restart())
        self.bind("<Return>", lambda _e: self._restart_if_over())

    def _on_direction_key(self, direction: Direction, _event: tk.Event) -> None:
        self._engine.change_direction(direction)

    def _toggle_pause(self) -> None:
        self._engine.toggle_pause()
        self._render()

    def _restart(self) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
        self._engine.reset()
        self._render()
        self._schedule_tick()

    def _restart_if_over(self) -> None:
        if self._engine.state == GameState.GAME_OVER:
            self._restart()

    def _schedule_tick(self) -> None:
        self._after_id = self.after(self._engine.delay_ms, self._tick)

    def _tick(self) -> None:
        self._engine.update()
        self._render()
        self._schedule_tick()

    def _render(self) -> None:
        self._score_var.set(f"Рахунок: {self._engine.score}")
        self._best_var.set(f"Рекорд: {self._engine.high_score}")
        self._canvas.delete("entity")
        self._canvas.delete("overlay_text")

        for obj in self._engine.get_objects():
            obj.draw(self._canvas)

        cx = (GRID_WIDTH * CELL_SIZE) // 2
        cy = (GRID_HEIGHT * CELL_SIZE) // 2

        if self._engine.state == GameState.PAUSED:
            self._canvas.create_text(
                cx,
                cy,
                text="ПАУЗА\nНатисніть Space для продовження",
                fill=COLORS["text"],
                font=("Segoe UI", 16, "bold"),
                justify=tk.CENTER,
                tags="overlay_text",
            )
        elif self._engine.state == GameState.GAME_OVER:
            self._canvas.create_text(
                cx,
                cy,
                text=f"ГРУ ЗАВЕРШЕНО\nРахунок: {self._engine.score}\nEnter або R — нова гра",
                fill=COLORS["food"],
                font=("Segoe UI", 16, "bold"),
                justify=tk.CENTER,
                tags="overlay_text",
            )


def main() -> None:
    app = SnakeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
