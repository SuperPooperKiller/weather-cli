# -*- coding: utf-8 -*-
"""Багнутый скрипт для отладки (ЛР 11, Этап 2).

Вариант: Closure_4 — «Метеостанция (Weather Station)».
В скрипте 7 багов. Найдите их через отладчик (точки останова).
"""

import functools
from typing import Callable, List

Transformer = Callable[[List[float]], List[float]]


# ============================================================
# ЗАДАНИЕ 1. Фабрика преобразователей погоды
# ============================================================

def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает функцию, конвертирующую температуру из Цельсия в Фаренгейт (F = C * 9/5 + 32)."""
    def to_fahrenheit(data: List[float]) -> List[float]:
        return [c * 9 / 5 - 32 for c in data]
    to_fahrenheit.__name__ = "celsius_to_fahrenheit"
    return to_fahrenheit


def create_rainfall_filter(min_mm: float) -> Transformer:
    """Возвращает функцию, оставляющую только записи об осадках не менее min мм."""
    def rainfall_filter(data: List[float]) -> List[float]:
        return [mm for mm in data if mm == min_mm]
    rainfall_filter.__name__ = f"rainfall_filter(>={min_mm}mm)"
    return rainfall_filter


def create_pressure_normalizer(reference: float) -> Transformer:
    """Возвращает функцию, нормализующую давление относительно эталона (вычитает reference)."""
    def pressure_normalizer(data: List[float]) -> List[float]:
        return [p + reference for p in data]
    pressure_normalizer.__name__ = f"pressure_normalizer(ref={reference})"
    return pressure_normalizer


def create_pipeline(transformers: List[Transformer]) -> Transformer:
    """Возвращает функцию, применяющую список преобразователей последовательно."""
    def pipeline(data: List[float]) -> List[float]:
        result = data
        sorted_transformers = sorted(transformers, key=lambda x: x.__name__)
        for t in sorted_transformers:
            result = t(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# ЗАДАНИЕ 2. Декораторы
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# ЗАДАНИЕ 3. Класс-отчёт о погоде
# ============================================================

class WeatherReport:
    """Класс-отчёт о погоде, хранящий список числовых данных и применяющий преобразователи."""

    def __init__(self, data: List[float]):
        self._data = data
        self._history: List[str] = []

    def __call__(self, transformer: Callable) -> None:
        """Применяет преобразователь к данным, мутирует объект, обновляет историю."""
        transformer(self._data)
        name = getattr(transformer, '__name__', str(transformer))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._data)

    def __str__(self) -> str:
        preview = self._data[:5]
        values = ", ".join(f"{v:.2f}" for v in preview)
        result = f"Отчёт о погоде: [{values}"
        if len(self._data) > 5:
            result += f", ... и ещё {len(self._data) - 5} значений"
        result += "]"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def data(self) -> List[float]:
        return list(self._data)


# ============================================================
# ЗАДАНИЕ 4. Класс-конвейер обработки данных
# ============================================================

class WeatherPipeline:
    """Класс-конвейер, применяющий список преобразователей к данным последовательно."""

    def __init__(self, transformers: List[Transformer]):
        self._transformers = list(transformers)

    def process(self, data: List[float]) -> List[float]:
        """Применяет все преобразователи последовательно с логированием."""
        current = data
        for t in self._transformers:
            name = getattr(t, '__name__', str(t))
            current = t(current)
            print(f"[{name}] значений: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} значений")
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self):
        return iter(self._transformers)


# ============================================================
# Тестовые данные
# ============================================================

TEMPERATURES = [0.0, 10.0, 25.0, -5.0]
RAINFALL = [0.0, 2.5, 5.0, 1.0]
PRESSURE = [760.0, 750.0, 745.0]


# ============================================================
# ДЕМОНСТРАЦИЯ
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование багнутого скрипта (Closure_4)")
    print("=" * 60)

    # Тест 1: Конверсия температур
    print("\n--- Тест 1: Конверсия Цельсий → Фаренгейт ---")
    to_fahrenheit = create_celsius_to_fahrenheit()
    result = to_fahrenheit([0.0, 100.0])
    print(f"Результат: {result}")
    print("Ожидаем: [32.0, 212.0]")

    # Тест 2: Фильтр осадков >= 2.5
    print("\n--- Тест 2: Фильтр осадков (>= 2.5 мм) ---")
    rf = create_rainfall_filter(2.5)
    result = rf(RAINFALL)
    print(f"Записей с осадками >= 2.5: {len(result)} (ожидаем 2: значения 2.5 и 5.0)")

    # Тест 3: Нормализация давления
    print("\n--- Тест 3: Нормализация давления (эталон 760) ---")
    pn = create_pressure_normalizer(760.0)
    result = pn([760.0, 750.0])
    print(f"Результат: {result}")
    print("Ожидаем: [0.0, -10.0]")

    # Тест 4: Порядок конвейера
    print("\n--- Тест 4: Конвейер [фильтр осадков, нормализация] ---")
    pipeline = create_pipeline([
        create_rainfall_filter(1.0),
        create_pressure_normalizer(5.0),
    ])
    result = pipeline(RAINFALL)
    print(f"Результат: {result}")
    print("Ожидаем: фильтр осадков ДОЛЖЕН примениться первым")

    # Тест 5: Копия данных
    print("\n--- Тест 5: Независимость данных ---")
    report = WeatherReport(TEMPERATURES)
    TEMPERATURES.append(999.0)
    print(f"Внешний список изменился. В отчёте значений: {len(report)} (ожидаем 4)")

    # Тест 6: __call__ обновляет данные
    print("\n--- Тест 6: __call__ обновляет данные ---")
    report2 = WeatherReport([0.0, 100.0])
    report2(create_celsius_to_fahrenheit())
    print(f"Данные после конверсии: {report2.data}")
    print(f"История: {report2.history()}")
    print("Ожидаем: данные изменились на Фаренгейты, история непустая")

    # Тест 7: Конвейер не мутирует исходные данные
    print("\n--- Тест 7: Конвейер не мутирует исходные данные ---")
    original = [1.0, 2.0, 3.0]
    wp = WeatherPipeline([create_pressure_normalizer(1.0)])
    result = wp.process(original)
    print(f"Исходные данные после конвейера: {original}")
    print("Ожидаем: [1.0, 2.0, 3.0] (без изменений)")

    print("\n" + "=" * 60)
