from typing import Any, Callable, Dict, List, Optional


class WeatherReport:
    """Хранит числовые данные и историю применённых преобразователей."""

    def __init__(self, data: List[float]) -> None:
        self._data = data
        self._history: List[str] = []

    def __call__(self, transformer: Callable[[List[float]], List[float]]) -> "WeatherReport":
        self._data = transformer(self._data)
        self._history.append(transformer.__name__)
        return self

    def __len__(self) -> int:
        return len(self._data)

    def __str__(self) -> str:
        return f"WeatherReport: {', '.join(map(str, self._data))}"

    def history(self) -> List[str]:
        """Возвращает имена применённых преобразователей."""
        return self._history

    @property
    def data(self) -> List[float]:
        """Возвращает копию текущих данных."""
        return list(self._data)

    def stats(self) -> Dict[str, Optional[Any]]:
        """Возвращает количество, минимум, максимум, среднее и уникальные."""
        if not self._data:
            return {"count": 0, "min": None, "max": None,
                    "mean": None, "unique": 0}
        return {
            "count": len(self._data),
            "min": min(self._data),
            "max": max(self._data),
            "mean": sum(self._data) / len(self._data),
            "unique": len(set(self._data)),
        }