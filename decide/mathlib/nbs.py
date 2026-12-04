"""The Nash bargaining solution (NBS) of one issue and its inverse.

The NBS is the mean of the positions, weighted by salience times power:

    O = sum(x_i * s_i * c_i) / sum(s_i * c_i)

The operand order inside the products is fixed (``x * s * c`` and ``s * c``).
``Decimal`` multiplication rounds to the context precision, so reordering the
factors can change the last digit of a result.
"""

from collections.abc import Iterable
from decimal import Decimal

from decide.mathlib.errors import divide


def weight_sum(weights: Iterable[tuple[Decimal, Decimal]]) -> Decimal:
    """Return the NBS denominator ``sum(s_i * c_i)``.

    :param weights: one ``(salience, power)`` pair per actor
    """
    return sum((salience * power for salience, power in weights), Decimal(0))


def weighted_position_sum(actors: Iterable[tuple[Decimal, Decimal, Decimal]]) -> Decimal:
    """Return the NBS numerator ``sum(x_i * s_i * c_i)``.

    :param actors: one ``(position, salience, power)`` triple per actor
    """
    return sum(
        (position * salience * power for position, salience, power in actors),
        Decimal(0),
    )


def nash_bargaining_solution(numerator: Decimal, denominator: Decimal) -> Decimal:
    """Return ``numerator / denominator``, or zero when nobody carries any weight.

    :param numerator: see :func:`weighted_position_sum`
    :param denominator: see :func:`weight_sum`
    """
    if denominator == 0:
        return Decimal(0)

    return numerator / denominator


def solve_position(
    target_nbs: Decimal,
    denominator: Decimal,
    known_weighted_sum: Decimal,
    salience: Decimal,
    power: Decimal,
) -> Decimal:
    """Solve the NBS equation for one actor so the outcome becomes ``target_nbs``.

        (target_nbs * sum(s * c) - known_weighted_sum) / (s_i * c_i)

    What comes back depends on what ``known_weighted_sum`` holds:

    * the weighted positions of all *other* actors: the absolute position the
      actor has to take;
    * the weighted positions of *all* actors, this one included: the shift the
      actor has to make from its current position.

    :param target_nbs: the outcome to reach
    :param denominator: see :func:`weight_sum`, over all actors on the issue
    :param known_weighted_sum: see :func:`weighted_position_sum`
    :param salience: salience of the actor that moves
    :param power: power of the actor that moves
    """
    return divide(
        target_nbs * denominator - known_weighted_sum,
        salience * power,
        "salience * power of the moving actor",
    )
