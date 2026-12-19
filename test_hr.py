import unittest
from datetime import date
from employee import completed_service_months, rounded_service_years
from balance import earned_leave_days, remaining_leave_days
from leave import register_leave


class TestEmployee(unittest.TestCase):

    def test_same_date(self):
        self.assertEqual(
            completed_service_months(date(2026, 1, 1), date(2026, 1, 1)), 0
        )

    def test_service_10_years_5_months(self):
        self.assertEqual(
            completed_service_months(date(2016, 1, 15), date(2026, 6, 15)), 125
        )

    def test_service_10_years_6_months(self):
        self.assertEqual(
            completed_service_months(date(2016, 1, 15), date(2026, 7, 15)), 126
        )

    def test_month_end(self):
        self.assertEqual(
            completed_service_months(date(2026, 1, 31), date(2026, 2, 28)), 1
        )

    def test_future_hire_date(self):
        with self.assertRaises(ValueError):
            completed_service_months(date(2027, 1, 1), date(2026, 1, 1))

    def test_rounding_below_boundary(self):
        self.assertEqual(rounded_service_years(125), 10)

    def test_rounding_at_boundary(self):
        self.assertEqual(rounded_service_years(126), 11)


class TestBalance(unittest.TestCase):

    def test_zero_service(self):
        self.assertEqual(earned_leave_days(0), 0)

    def test_annual_leave(self):
        self.assertEqual(earned_leave_days(12), 36)

    def test_actual_service(self):
        self.assertEqual(earned_leave_days(125), 375)
        self.assertEqual(earned_leave_days(126), 378)

    def test_remaining_balance(self):
        self.assertEqual(remaining_leave_days(12, 10), 26)

    def test_zero_balance(self):
        self.assertEqual(remaining_leave_days(12, 36), 0)

    def test_negative_service(self):
        with self.assertRaises(ValueError):
            earned_leave_days(-1)

    def test_negative_used_days(self):
        with self.assertRaises(ValueError):
            remaining_leave_days(12, -5)

    def test_insufficient_balance(self):
        with self.assertRaises(ValueError):
            remaining_leave_days(12, 37)

    def test_invalid_months_type(self):
        with self.assertRaises(TypeError):
            earned_leave_days(12.5)

    def test_invalid_leave_type(self):
        with self.assertRaises(TypeError):
            remaining_leave_days(12, 2.5)


class TestLeave(unittest.TestCase):

    def setUp(self):
        self.history = []
        self.today = date(2026, 12, 19)

    def test_valid_leave(self):
        result = register_leave(12, 10, self.history, 5, self.today)
        self.assertEqual(result, 21)
        self.assertEqual(self.history, [
            {"days": 5, "date": "2026-12-19"}
        ])

    def test_exact_balance(self):
        result = register_leave(12, 10, self.history, 26, self.today)
        self.assertEqual(result, 0)

    def test_multiple_leaves(self):
        register_leave(12, 10, self.history, 5, self.today)
        result = register_leave(12, 10, self.history, 3, self.today)
        self.assertEqual(result, 18)
        self.assertEqual(len(self.history), 2)

    def test_excessive_leave(self):
        with self.assertRaises(ValueError):
            register_leave(12, 10, self.history, 27, self.today)
        self.assertEqual(self.history, [])

    def test_zero_leave(self):
        with self.assertRaises(ValueError):
            register_leave(12, 10, self.history, 0, self.today)

    def test_negative_leave(self):
        with self.assertRaises(ValueError):
            register_leave(12, 10, self.history, -3, self.today)

    def test_fractional_leave(self):
        with self.assertRaises(TypeError):
            register_leave(12, 10, self.history, 2.5, self.today)

    def test_boolean_leave(self):
        with self.assertRaises(TypeError):
            register_leave(12, 10, self.history, True, self.today)

    def test_invalid_date(self):
        with self.assertRaises(TypeError):
            register_leave(12, 10, self.history, 5, "invalid")

    def test_invalid_opening_balance(self):
        with self.assertRaises(ValueError):
            register_leave(12, -5, self.history, 5, self.today)


if __name__ == "__main__":
    unittest.main()