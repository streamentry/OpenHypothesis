"""Exact base-ten input accounting independent of Decimal arithmetic contexts.

Decimal parses the literal without rounding. Fractions then represent its exact
value, so addition and conservation checks cannot depend on Decimal precision.
Only the validated aggregates are used for floating-point normalization.
"""

from decimal import Decimal, InvalidOperation
from fractions import Fraction
import math
import re


NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


class NumericGate(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def parse_exact(token, maximum):
    if not isinstance(token, str) or NUMBER.fullmatch(token) is None:
        raise NumericGate("invalid_count_estimate")
    try:
        value = Decimal(token)
    except InvalidOperation as error:
        raise NumericGate("invalid_count_estimate") from error
    if not value.is_finite() or value < 0 or value > maximum:
        raise NumericGate("invalid_count_estimate")
    return Fraction(value)


def magnitude_gate(value, maximum, code):
    if value < 0 or value > maximum:
        raise NumericGate(code)


def checked_binary64(value, relative_tolerance):
    """Compare binary64 error exactly as a rational number, not a rounded ratio."""
    try:
        converted = float(value)
    except (OverflowError, ValueError) as error:
        raise NumericGate("float_conversion") from error
    if not math.isfinite(converted) or (value > 0 and converted <= 0) or (value == 0 and converted != 0):
        raise NumericGate("float_conversion")
    error = abs(Fraction.from_float(converted) - value) / value if value else Fraction(0)
    if error > relative_tolerance:
        raise NumericGate("float_conversion_error")
    return converted, error


def decimal_text(value):
    """Canonical exact decimal text for rational values with finite base-ten form."""
    value = Fraction(value)
    if value == 0:
        return "0"
    numerator, denominator = value.numerator, value.denominator
    twos = fives = 0
    while denominator % 2 == 0:
        denominator //= 2
        twos += 1
    while denominator % 5 == 0:
        denominator //= 5
        fives += 1
    if denominator != 1:
        raise ValueError("Not a finite decimal value")
    places = max(twos, fives)
    coefficient = abs(numerator) * 2 ** (places - twos) * 5 ** (places - fives)
    digits = str(coefficient)
    if places:
        digits = digits.zfill(places + 1)
        text = (digits[:-places] + "." + digits[-places:]).rstrip("0").rstrip(".")
    else:
        text = digits
    return ("-" if numerator < 0 else "") + text


def error_record(value):
    return {"maximum_relative_error": float(value),
            "maximum_relative_error_exact_numerator": str(value.numerator),
            "maximum_relative_error_exact_denominator": str(value.denominator)}


def canonical_decimal_text(value):
    """Canonical coefficient/exponent spelling without context rounding."""
    if not value:
        return "0"
    exact = Decimal(decimal_text(value))
    sign, digits, exponent = exact.as_tuple()
    digits = list(digits)
    while digits[-1] == 0:
        digits.pop()
        exponent += 1
    return str(Decimal((sign, tuple(digits), exponent)))
