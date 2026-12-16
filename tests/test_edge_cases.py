import pytest

from src.weathercli import WeatherReport
from src.weathercli.factories import create_pressure_normalizer, create_rainfall_filter


def test_empty_report_has_no_mean():
    assert WeatherReport([]).stats()["mean"] is None


def test_single_reading_equals_mean():
    assert WeatherReport([7.5]).stats()["mean"] == 7.5


def test_rainfall_filter_returns_empty_list_when_all_values_are_below_limit():
    assert create_rainfall_filter(5)([0, 1, 4.9]) == []


def test_pressure_normalizer_rejects_text():
    with pytest.raises(TypeError):
        create_pressure_normalizer(760)(["ошибка"])
