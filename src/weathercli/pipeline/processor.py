"""Класс-конвейер, последовательно применяющий преобразователи."""
from typing import Callable, Iterator, List

Transformer = Callable[[List[float]], List[float]]


class WeatherPipeline:
    """Применяет список преобразователей к данным и показывает шаги."""

    def __init__(self, transformers: List[Transformer], verbose: bool = True) -> None:
        self._transformers = transformers
        self._verbose = verbose

    def process(self, data: List[float]) -> List[float]:
        """Применяет все преобразователи и возвращает итоговый результат."""
        current = data
        for transformer in self._transformers:
            current = transformer(current)
            if self._verbose:
                print(f"  {transformer.__name__} -> {current}")
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self) -> Iterator[Transformer]:
        return iter(self._transformers)
