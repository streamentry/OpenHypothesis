"""Synthetic fractional-domain edge cases; no source or target access."""

from decimal import Decimal, localcontext
from fractions import Fraction
import math
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_fraction import NumericGate, checked_binary64, decimal_text, magnitude_gate, parse_exact


MAXIMUM = 2**53 - 1
TOLERANCE = Fraction(1, 10**12)


class ExactFractionTests(unittest.TestCase):
    def test_fractional_and_scientific_literals_are_exact_and_canonical(self):
        examples = {"6530.978": Fraction(3265489, 500), "0.022": Fraction(11, 500),
                    "1.20e-4": Fraction(3, 25000), "+1.000": Fraction(1), "-0": Fraction(0)}
        for literal, expected in examples.items():
            with self.subTest(literal=literal):
                self.assertEqual(parse_exact(literal, MAXIMUM), expected)
                self.assertEqual(Fraction(Decimal(decimal_text(expected))), expected)

    def test_malformed_negative_nonfinite_and_above_cap_literals_fail(self):
        for literal in ("", "nan", "NaN", "Inf", "-0.1", " 1", "1 ", "1_000", "9007199254740991.0000000001"):
            with self.subTest(literal=literal), self.assertRaises(NumericGate):
                parse_exact(literal, MAXIMUM)

    def test_exact_sum_retains_term_lost_by_default_decimal_context(self):
        large, tiny = "9007199254740990", "1e-40"
        exact = parse_exact(large, MAXIMUM) + parse_exact(tiny, MAXIMUM)
        with localcontext() as context:
            context.prec = 28
            self.assertEqual(Decimal(large) + Decimal(tiny), Decimal(large))
        self.assertNotEqual(exact, Fraction(Decimal(large)))
        self.assertEqual(decimal_text(exact), large + "." + "0" * 39 + "1")
        magnitude_gate(exact, MAXIMUM, "aggregate_overflow")
        checked_binary64(exact, TOLERANCE)

    def test_exact_cap_blocks_overflow_hidden_by_binary64_rounding(self):
        over = Fraction(MAXIMUM) + Fraction(1, 10**40)
        self.assertEqual(float(over), float(MAXIMUM))
        with self.assertRaisesRegex(NumericGate, "library_total_overflow"):
            magnitude_gate(over, MAXIMUM, "library_total_overflow")

    def test_exact_target_threshold_differs_from_rounded_binary64(self):
        below = parse_exact("9.99999999999999999", MAXIMUM)
        converted, _ = checked_binary64(below, TOLERANCE)
        self.assertEqual(converted, 10.0)
        self.assertFalse(below >= 10)
        self.assertTrue(parse_exact("10.00000000000000000", MAXIMUM) >= 10)

    def test_underflow_and_inaccurate_subnormal_are_rejected(self):
        for literal in ("1e-400", "5e-324", "1e-320"):
            with self.subTest(literal=literal), self.assertRaises(NumericGate):
                checked_binary64(parse_exact(literal, MAXIMUM), TOLERANCE)
        value, error = checked_binary64(parse_exact("1e-300", MAXIMUM), TOLERANCE)
        self.assertTrue(math.isfinite(value) and value > 0)
        self.assertLessEqual(error, TOLERANCE)
        self.assertEqual(checked_binary64(Fraction(0), TOLERANCE), (0.0, Fraction(0)))

    def test_duplicate_feature_aggregation_preserves_fractional_library_totals(self):
        rows = [("A", ["6530.978", "1e-40"]), ("B", ["1.1", "3.14"]),
                ("A", ["0.022", "2e-40"]), ("B", ["1.1", "3.14"])]
        groups, totals = {}, [Fraction(0), Fraction(0)]
        for name, literals in rows:
            values = [parse_exact(token, MAXIMUM) for token in literals]
            groups[name] = [left + right for left, right in zip(groups.get(name, [Fraction(0), Fraction(0)]), values)]
            totals = [left + right for left, right in zip(totals, values)]
        self.assertEqual(groups["A"], [Fraction(6531), Fraction(3, 10**40)])
        self.assertEqual(groups["B"], [Fraction(11, 5), Fraction(157, 25)])
        self.assertEqual(totals, [sum(column) for column in zip(*groups.values())])

    def test_conversion_error_comparison_is_exact_at_tolerance_boundary(self):
        literal = parse_exact("0.1", MAXIMUM)
        binary_error = abs(Fraction.from_float(float(literal)) - literal) / literal
        self.assertEqual(checked_binary64(literal, binary_error)[1], binary_error)
        with self.assertRaises(NumericGate):
            checked_binary64(literal, binary_error * Fraction(999999, 1000000))


if __name__ == "__main__":
    unittest.main()
