import pytest

from src.weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)


@pytest.fixture
def rainfall():
    return [0.2, 1.5, 4.9, 5.0, 12.3]


@pytest.mark.parametrize("celsius, fahrenheit", [(-40, -40), (0, 32), (20, 68), (100, 212)])
def test_celsius_to_fahrenheit_converts_temperature(celsius, fahrenheit):
    convert = create_celsius_to_fahrenheit()
    assert convert([celsius]) == [fahrenheit]


def test_rainfall_filter_keeps_values_at_or_above_threshold(rainfall):
    assert create_rainfall_filter(5)(rainfall) == [5.0, 12.3]


def test_rainfall_filters_keep_independent_thresholds(rainfall):
    light = create_rainfall_filter(1)
    heavy = create_rainfall_filter(10)
    assert light(rainfall) == [1.5, 4.9, 5.0, 12.3]
    assert heavy(rainfall) == [12.3]


def test_pressure_normalizer_subtracts_reference():
    normalize = create_pressure_normalizer(760)
    assert normalize([755, 760, 768]) == [-5, 0, 8]


def test_pipeline_filters_before_subtracting_reference():
    process = create_pipeline([create_rainfall_filter(2), create_pressure_normalizer(1)])
    assert process([1, 2, 3]) == [1, 2]


def test_temperature_converter_accepts_empty_input():
    assert create_celsius_to_fahrenheit()([]) == []
