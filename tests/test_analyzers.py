import pytest

from src.weathercli import WeatherReport
from src.weathercli.factories import create_pressure_normalizer, create_rainfall_filter


@pytest.fixture
def report():
    return WeatherReport([1.0, 2.0, 3.0])


def test_report_length_reflects_filtered_data(report):
    report(create_rainfall_filter(2))
    assert len(report) == 2


def test_call_updates_report_in_place(report):
    result = report(create_pressure_normalizer(1))
    assert result is report
    assert report.data == [0, 1, 2]


def test_report_string_lists_values(report):
    assert str(report) == "WeatherReport: 1.0, 2.0, 3.0"


def test_history_records_transformers_in_order(report):
    report(create_rainfall_filter(2))
    report(create_pressure_normalizer(1))
    assert report.history() == ["rainfall_filter", "pressure_normalizer"]
