import json
from pathlib import Path

__all__ = ["ScoreManager"]


class ScoreManager:
    def __init__(self, storage_path: Path | None = None) -> None:
        self._path = storage_path or Path(__file__).resolve().parent / "highscore.json"
        self._score: int = 0
        self._high_score: int = self._load_high_score()

    @property
    def score(self) -> int:
        return self._score

    @property
    def high_score(self) -> int:
        return self._high_score

    def add(self, points: int) -> None:
        self._score += points
        if self._score > self._high_score:
            self._high_score = self._score
            self._save_high_score()

    def reset(self) -> None:
        self._score = 0

    def _load_high_score(self) -> int:
        if not self._path.exists():
            return 0
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            return max(0, int(data.get("high_score", 0)))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return 0

    def _save_high_score(self) -> None:
        try:
            payload = json.dumps({"high_score": self._high_score}, indent=2)
            self._path.write_text(payload, encoding="utf-8")
        except OSError:
            pass
