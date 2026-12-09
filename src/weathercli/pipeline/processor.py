"""Класс-конвейер, последовательно применяющий преобразователи."""
import logging
from typing import Callable, Iterator, List

Transformer = Callable[[List[float]], List[float]]

logger = logging.getLogger("weathercli.pipeline")


class WeatherPipeline:
    """Применяет список преобразователей к данным и логирует шаги."""

    def __init__(self, transformers: List[Transformer]) -> None:
        self._transformers = list(transformers)

    def process(self, data: List[float]) -> List[float]:
        """Применяет все преобразователи и возвращает итоговый результат."""
        current = list(data)
        for transformer in self._transformers:
            current = transformer(current)
            logger.debug("[%s] значений после шага: %d",
                         transformer.__name__, len(current))
        logger.debug("Конвейер завершён, итого значений: %d", len(current))
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self) -> Iterator[Transformer]:
        return iter(self._transformers)
