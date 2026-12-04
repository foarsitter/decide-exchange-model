from decimal import Decimal


class ZeroWeightError(ZeroDivisionError):
    """A formula would divide by a weight (salience, power or their sum) that is zero.

    Subclasses ``ZeroDivisionError`` so code that already handled the bare
    ``decimal.DivisionByZero`` keeps working.
    """


def divide(numerator: Decimal, divisor: Decimal, divisor_name: str) -> Decimal:
    """Divide, naming the offending quantity when the divisor is zero."""
    if divisor == 0:
        msg = f"Cannot divide by {divisor_name}: it is zero."
        raise ZeroWeightError(msg)

    return numerator / divisor
