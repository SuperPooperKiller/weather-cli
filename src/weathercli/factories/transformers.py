"""Фабрики-замыкания, создающие преобразователи погодных данных."""
from typing import Callable, Iterable, List

Transformer = Callable[[List[float]], List[float]]

def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает функцию перевода температур из Цельсия в Фаренгейт."""
    def celsius_to_fahrenheit(data: List[float]) -> List[float]:
        return [c * 9 / 5 + 32 for c in data]
    return celsius_to_fahrenheit


def create_rainfall_filter(min_mm: float) -> Transformer:
    """Возвращает фильтр, оставляющий осадки не менее min_mm миллиметров."""
    def rainfall_filter(data: List[float]) -> List[float]:
        return [x for x in data if x >= min_mm]
    return rainfall_filter


def create_pressure_normalizer(reference: float) -> Transformer:
    """Возвращает функцию, вычитающую эталонное давление из каждого значения."""
    def pressure_normalizer(data: List[float]) -> List[float]:
        return [p - reference for p in data]
    return pressure_normalizer


def create_pipeline(transformers: Iterable[Transformer]) -> Transformer:
    """Возвращает функцию, последовательно применяющую преобразователи."""
    transformers = list(transformers)

    def pipeline(data: List[float]) -> List[float]:
        result = data
        for t in transformers:
            result = t(result)
        return result
    return pipeline
