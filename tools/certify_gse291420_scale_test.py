"""Counterexamples and boundaries for the independent exact certificate."""
import unittest
from fractions import Fraction

from certify_gse291420_scale import CAP, median_power, nearest, unique_bound


class ExactCertificateTests(unittest.TestCase):
    def test_middle_pair_on_power_scale(self):
        # Ratios raised to the second power are 4 and 1, so s^4 is 4, not 1.5^4.
        self.assertEqual(median_power([(4, 4), (3, 9)], 2), 4)
        self.assertEqual(median_power([(2, 10), (2, 8), (7, 7)], 2), Fraction(1, 4))

    def test_exact_spacing_threshold_and_nonzero(self):
        self.assertEqual(nearest(10**12 + 101, 10**12), 1)
        for p, q in [(10**12 + 102, 10**12), (1, 10**15), (CAP + 1, 1), (3, 2)]:
            with self.assertRaises(ValueError):
                nearest(p, q)

    def test_proof_fails_closed_outside_assumptions(self):
        unique_bound(Fraction(39, 100), 10, 45, CAP)
        for u, k, n, cap in [(Fraction(38, 100), 10, 45, CAP),
                             (1, 9, 45, CAP), (1, 10, 45, 2**32 - 1)]:
            with self.assertRaises(ValueError):
                unique_bound(Fraction(u), k, n, cap)
