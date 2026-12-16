import pytest

from src.weathercli import WeatherPipeline
from src.weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)


@pytest.fixture
def transformers():
    return [
        create_celsius_to_fahrenheit(),
        create_pressure_normalizer(50),
        create_rainfall_filter(10),
    ]


def test_process_applies_steps_in_order(transformers):
    pipeline = WeatherPipeline(transformers)
    assert pipeline.process([0, 10, 20, 30]) == [18, 36]


def test_length_counts_transformers(transformers):
    assert len(WeatherPipeline(transformers)) == 3


def test_iteration_preserves_transformer_order(transformers):
    assert list(WeatherPipeline(transformers)) == transformers
