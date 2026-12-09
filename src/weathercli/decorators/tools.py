"""Декораторы для функций обработки погодных данных."""
import functools
from typing import Any, Callable


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Выводит в консоль имя, аргументы и результат каждого вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG] Вызов '{func.__name__}' с аргументами {args, kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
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
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
            raise last_exception
        return wrapper
    return decorator
