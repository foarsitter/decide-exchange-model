"""Exchange ratios, moves and utilities of a position exchange between two actors.

An exchange ratio is the shift an actor causes in the outcome (the NBS) of the
issue it supplies. ``denominator`` is always ``sum(s * c)`` over all actors on
that issue, see :func:`decide.mathlib.nbs.weight_sum`.
"""

from decimal import Decimal

from decide.mathlib.errors import divide


def exchange_ratio(
    delta_x: Decimal,
    salience: Decimal,
    power: Decimal,
    denominator: Decimal,
) -> Decimal:
    """Return the outcome shift caused by an actor moving ``delta_x``.

        delta_x * s * c / sum(s * c)

    :param delta_x: the absolute distance between the old and the new position
    :param salience: salience of the moving actor on the issue
    :param power: power of the moving actor on the issue
    :param denominator: ``sum(s * c)`` over all actors on the issue
    """
    return divide(delta_x * salience * power, denominator, "sum(salience * power)")


def reverse_move(
    exchange_ratio: Decimal,
    salience: Decimal,
    power: Decimal,
    denominator: Decimal,
) -> Decimal:
    """Return the move an actor has to make to cause ``exchange_ratio``.

        exchange_ratio * sum(s * c) / (c * s)

    The inverse of :func:`exchange_ratio`.
    """
    return divide(
        exchange_ratio * denominator,
        power * salience,
        "salience * power of the moving actor",
    )


def counter_exchange_ratio(
    supply_exchange_ratio: Decimal,
    supplier_supply_salience: Decimal,
    demander_demand_salience: Decimal,
    supplier_demand_salience: Decimal,
    demander_supply_salience: Decimal,
) -> Decimal:
    """Return the exchange ratio on the other issue that makes both gains equal.

    Actor i supplies issue p and demands issue q; actor j does the opposite.
    Given the ratio on p, the ratio on q is

        (s_ip + s_jp) / (s_iq + s_jq) * ratio_p

    :param supply_exchange_ratio: the ratio on the issue the supplier gives up
    :param supplier_supply_salience: ``s_ip``
    :param demander_demand_salience: ``s_jp``, the other actor on that same issue
    :param supplier_demand_salience: ``s_iq``
    :param demander_supply_salience: ``s_jq``, the other actor on that same issue
    """
    return (
        divide(
            supplier_supply_salience + demander_demand_salience,
            supplier_demand_salience + demander_supply_salience,
            "the summed saliences on the demanded issue",
        )
        * supply_exchange_ratio
    )


def expected_utility(
    supply_issue_ratio: Decimal,
    supply_salience: Decimal,
    demand_issue_ratio: Decimal,
    demand_salience: Decimal,
) -> Decimal:
    """Return the size of an actor's utility change in an exchange.

    The actor loses on the issue it supplies and wins on the issue it demands:

        | supply_issue_ratio * supply_salience - demand_issue_ratio * demand_salience |

    :param supply_issue_ratio: the outcome shift on the issue the actor supplies
    :param supply_salience: salience of the actor on that issue
    :param demand_issue_ratio: the outcome shift on the issue the actor demands
    :param demand_salience: salience of the actor on that issue
    """
    return abs(supply_issue_ratio * supply_salience - demand_issue_ratio * demand_salience)


def demand_ratio_for_utility(
    utility: Decimal,
    supply_exchange_ratio: Decimal,
    supply_salience: Decimal,
    demand_salience: Decimal,
) -> Decimal:
    """Return the ratio an actor needs on its demand issue to end up with ``utility``.

    (utility + supply_exchange_ratio * supply_salience) / demand_salience
    """
    return divide(
        utility + supply_exchange_ratio * supply_salience,
        demand_salience,
        "the demand salience",
    )


def supply_ratio_for_utility(
    utility: Decimal,
    demand_exchange_ratio: Decimal,
    demand_salience: Decimal,
    supply_salience: Decimal,
) -> Decimal:
    """Return the ratio an actor gives on its supply issue to end up with ``utility``.

        (utility - demand_exchange_ratio * demand_salience) / supply_salience

    The result is signed; the inverse of :func:`demand_ratio_for_utility`.
    """
    return divide(
        utility - demand_exchange_ratio * demand_salience,
        supply_salience,
        "the supply salience",
    )


def maximum_utilities(
    gain: Decimal,
    loss: Decimal,
    supply_salience: Decimal,
    opposite_demand_salience: Decimal,
) -> tuple[Decimal, Decimal]:
    """Return the highest utility an actor and its opposite can get from an exchange.

    Used by the randomized Equal Gain model to bound the gain it hands out.

    :param gain: what the actor wins on its demand issue
    :param loss: what the actor gives up on its supply issue
    :param supply_salience: salience of the actor on its supply issue
    :param opposite_demand_salience: salience of the opposite actor on that issue
    :return: ``(maximum for the actor, maximum for the opposite actor)``
    """
    share = divide(
        supply_salience,
        supply_salience + opposite_demand_salience,
        "the summed saliences on the supply issue",
    )

    delta_loss = divide(loss, share * opposite_demand_salience, "the weighted demand salience")
    delta_gain = divide(gain, share * supply_salience, "the weighted supply salience")

    opposite_maximum = share * opposite_demand_salience * delta_gain - loss
    maximum = gain - (share * supply_salience * delta_loss)

    return maximum, opposite_maximum


def utility_shift(
    outcome_before: Decimal,
    outcome_after: Decimal,
    position: Decimal,
    salience: Decimal,
) -> Decimal:
    """Return what an actor wins (positive) or loses when an outcome moves.

    (|outcome_before - x| - |outcome_after - x|) * s
    """
    return (abs(outcome_before - position) - abs(outcome_after - position)) * salience


def externality(
    supply_issue_shift: tuple[Decimal, Decimal, Decimal, Decimal],
    demand_issue_shift: tuple[Decimal, Decimal, Decimal, Decimal],
) -> Decimal:
    """Return the utility change of a bystander over both issues of an exchange.

    :param supply_issue_shift: ``(outcome_before, outcome_after, position, salience)``
    :param demand_issue_shift: the same four values for the other issue
    """
    return utility_shift(*supply_issue_shift) + utility_shift(*demand_issue_shift)


def new_start_position(
    salience: Decimal,
    position: Decimal,
    voting_position: Decimal,
    salience_weight: Decimal,
    fixed_weight: Decimal,
) -> Decimal:
    """Return the position an actor starts the next round with.

    The actor moves from ``position`` toward ``voting_position``; the less
    salient the issue is to the actor, the further it moves.

        (1 - s) * w_s * y  +  w_f * y  +  (1 - (1 - s) * w_s - w_f) * x

    :param salience: salience of the actor on the issue
    :param position: ``x``, the position before the round
    :param voting_position: ``y``, the position the actor voted for
    :param salience_weight: ``w_s``
    :param fixed_weight: ``w_f``
    """
    salience_part = (1 - salience) * salience_weight * voting_position
    fixed_part = fixed_weight * voting_position
    position_part = (1 - (1 - salience) * salience_weight - fixed_weight) * position

    return salience_part + fixed_part + position_part
