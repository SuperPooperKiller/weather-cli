"""Дымовые тесты класса-анализатора."""
import unittest

from src.weathercli import WeatherReport
from src.weathercli.factories import (create_pressure_normalizer,
                                  create_rainfall_filter)


class TestWeatherReport(unittest.TestCase):
    def test_call_mutates_and_records_history(self):
        report = WeatherReport([1.0, 2.0, 3.0])
        result = report(create_pressure_normalizer(1.0))
        self.assertIs(result, report)
        self.assertEqual(report.history(), ["pressure_normalizer"])

    def test_len(self):
        report = WeatherReport([1.0, 2.0, 3.0])
        report(create_rainfall_filter(2.0))
        self.assertEqual(len(report), 2)

    def test_str(self):
        self.assertEqual(str(WeatherReport([1.0, 2.0])),"WeatherReport: 1.0, 2.0")


