"""Декораторы для функций обработки погодных данных."""
import functools
import logging
from typing import Any, Callable

logger = logging.getLogger("weathercli.decorators")


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Пишет в лог (DEBUG) имя, аргументы и результат каждого вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов '%s' с аргументами %s", func.__name__, (args, kwargs))
        result = func(*args, **kwargs)
        logger.debug("Результат '%s': %s", func.__name__, result)
        return result
    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции, счётчик доступен в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Повторяет вызов до times раз, затем пробрасывает последнее исключение."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    logger.warning("Попытка %d/%d для '%s' не удалась: %s",
                                   attempt, times, func.__name__, exc)
            raise last_exception
        return wrapper
    return decorator
