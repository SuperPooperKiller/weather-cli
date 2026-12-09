import unittest

from src.weathercli.factories import (create_celsius_to_fahrenheit,
                                        create_pipeline,
                                        create_pressure_normalizer,
                                        create_rainfall_filter)


class TestFactories(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        f = create_celsius_to_fahrenheit()
        self.assertEqual(f([0, 20, 100]), [32, 68, 212])

    def test_rainfall_filters_are_independent(self):
        data = [0.2, 1.5, 4.9, 5.0, 12.3]
        self.assertEqual(create_rainfall_filter(1.0)(data),
                         [1.5, 4.9, 5.0, 12.3])
        self.assertEqual(create_rainfall_filter(5.0)(data), [5.0, 12.3])

    def test_pressure_normalizer(self):
        norm = create_pressure_normalizer(760)
        self.assertEqual(norm([755, 760, 768]), [-5, 0, 8])

    def test_pipeline_applies_in_order(self):
        pipe = create_pipeline([create_rainfall_filter(1.0),
                                create_pressure_normalizer(1.0)])
        self.assertEqual(pipe([0.5, 2.0, 3.5]), [1.0, 2.5])

    def test_empty_input(self):
        self.assertEqual(create_rainfall_filter(10)([]), [])
        self.assertEqual(create_celsius_to_fahrenheit()([]), [])

