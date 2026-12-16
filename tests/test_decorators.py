import logging

import pytest

from src.weathercli.decorators import count_calls, log_calls, retry
from src.weathercli.factories import create_rainfall_filter


def test_log_calls_records_call_and_result(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="weathercli.decorators"):
        assert add(3, 5) == 8
    assert "Вызов 'add' с аргументами ((3, 5), {})" in caplog.messages
    assert "Результат 'add': 8" in caplog.messages


def test_count_calls_increments_after_each_call():
    convert = count_calls(float)
    assert convert.call_count == 0
    convert(1)
    assert convert.call_count == 1
    convert(2)
    assert convert.call_count == 2


def test_count_calls_keeps_separate_counters():
    first = count_calls(float)
    second = count_calls(int)
    first(1)
    assert second.call_count == 0


def test_retry_succeeds_after_two_failures():
    attempts = 0

    @retry(times=3)
    def unstable():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ValueError("Нет данных")
        return 12

    assert unstable() == 12
    assert attempts == 3


def test_retry_raises_last_error_after_all_attempts():
    attempts = 0

    @retry(times=3)
    def broken():
        nonlocal attempts
        attempts += 1
        raise ValueError(f"Ошибка {attempts}")

    with pytest.raises(ValueError, match="^Ошибка 3$"):
        broken()
    assert attempts == 3


@pytest.mark.parametrize("decorate", [log_calls, count_calls, retry(times=2)])
def test_decorator_preserves_name_and_docstring(decorate):
    wrapped = decorate(create_rainfall_filter)
    assert wrapped.__name__ == create_rainfall_filter.__name__
    assert wrapped.__doc__ == create_rainfall_filter.__doc__
