"""Regression tests for missing and non-physical Kobe classification inputs."""

import unittest

from fra.analysis.status import classify_status


class StatusInputsTests(unittest.TestCase):
    def test_invalid_values_do_not_assign_a_quadrant(self):
        valid = dict(f_current=0.2, f_msy=0.3, biomass=120, b_msy=100)
        invalid_cases = (
            {"biomass": float("nan")},
            {"f_current": float("inf")},
            {"b_msy": float("inf")},
            {"f_msy": float("nan")},
            {"f_ratio_direct": float("inf")},
            {"b_ratio_direct": float("nan")},
            {"f_ratio_direct": -1},
            {"biomass": -1},
            {"f_current": 1e308, "f_msy": 1e-100},
        )
        for invalid in invalid_cases:
            with self.subTest(invalid=invalid):
                result = classify_status(**(valid | invalid))
                self.assertEqual(result.status, "unknown")

    def test_zero_is_a_valid_ratio(self):
        result = classify_status(f_current=0, f_msy=1, biomass=0, b_msy=1)
        self.assertEqual((result.status, result.b_ratio, result.f_ratio), ("overfished", 0, 0))

    def test_valid_direct_ratios_keep_precedence(self):
        result = classify_status(
            f_current=None, f_msy=None, biomass=None, b_msy=None,
            b_ratio_direct=1.2, f_ratio_direct=0,
        )
        self.assertEqual((result.status, result.b_ratio, result.f_ratio), ("healthy", 1.2, 0))
