"""Descriptive statistics. All variances are population variances (divide by n)."""

from collections.abc import Iterable
from collections.abc import Sequence
from decimal import Decimal
from functools import reduce
from operator import add

from decide.mathlib.errors import ZeroWeightError


def variance_around(values: Iterable[Decimal], centre: Decimal) -> Decimal:
    """Return the mean squared distance of ``values`` to ``centre``.

    With the mean as centre this is the variance; the models also use it with
    the Nash bargaining solution as centre.

    :raises ZeroWeightError: when ``values`` is empty
    """
    squares = [(value - centre) ** 2 for value in values]

    if not squares:
        msg = "Cannot take the variance of no values."
        raise ZeroWeightError(msg)

    return reduce(add, squares) / len(squares)


def average_and_variance(values: Sequence[Decimal]) -> tuple[Decimal, Decimal] | tuple[int, int]:
    """Return ``(mean, variance)`` of ``values``, or ``(0, 0)`` for an empty sequence.

    Works on floats as well, as long as the values are not mixed with decimals.
    """
    if not values:
        return 0, 0

    average = reduce(add, values) / len(values)

    return average, variance_around(values, average)
