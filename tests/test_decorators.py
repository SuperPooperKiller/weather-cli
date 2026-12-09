import unittest

from src.weathercli.decorators import count_calls, log_calls, retry


class TestDecorators(unittest.TestCase):
    def test_log_calls_keeps_result_and_name(self):
        @log_calls
        def add(a, b):
            return a + b

        result = add(3, 5)
        self.assertEqual(result, 8)
        self.assertEqual(add.__name__, "add")

    def test_count_calls_is_independent(self):
        @count_calls
        def first():
            return 1

        @count_calls
        def second():
            return 2

        first()
        first()
        second()
        self.assertEqual(first.call_count, 2)
        self.assertEqual(second.call_count, 1)

    def test_retry_succeeds_after_failures(self):
        attempts = []

        @retry(times=3)
        def unstable():
            attempts.append(1)
            if len(attempts) < 3:
                raise ValueError("fail")
            return "ok"

        self.assertEqual(unstable(), "ok")
        self.assertEqual(len(attempts), 3)

    def test_retry_raises_last_exception(self):
        @retry(times=2)
        def broken():
            raise ValueError("always")

        with self.assertRaises(ValueError):
            broken()

