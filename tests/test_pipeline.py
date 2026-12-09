import unittest

from src.weathercli.factories import (create_celsius_to_fahrenheit,
                                  create_pressure_normalizer,
                                  create_rainfall_filter)
from src.weathercli.pipeline import WeatherPipeline


class TestWeatherPipeline(unittest.TestCase):
    def setUp(self):
        self.transformers = [
            create_celsius_to_fahrenheit(),
            create_pressure_normalizer(50),
            create_rainfall_filter(10),
        ]

    def test_process_result(self):
        pipeline = WeatherPipeline(self.transformers)
        result = pipeline.process([0, 10, 20, 30])
        self.assertEqual(result, [18.0, 36.0])

    def test_len_and_iter(self):
        pipeline = WeatherPipeline(self.transformers)
        self.assertEqual(len(pipeline), 3)
        self.assertEqual([t.__name__ for t in pipeline],
                         ["celsius_to_fahrenheit", "pressure_normalizer",
                          "rainfall_filter"])

