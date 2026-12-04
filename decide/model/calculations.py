"""Adapters between the domain objects and the scalar math in :mod:`decide.mathlib`.

Every function here unpacks ``ActorIssue``/exchange-actor objects into scalars
and delegates the arithmetic. New formulas belong in ``decide.mathlib``; this
module must not import ``decide.model.base`` at runtime, so ``base`` can import
it at module level.
"""

from __future__ import annotations

import decimal
from typing import TYPE_CHECKING

from decide.mathlib import exchange
from decide.mathlib import nbs as nbs_math
from decide.mathlib import stats

if TYPE_CHECKING:
    from decimal import Decimal

    from decide.model import base


def nash_bargaining_solution(actor_issues, denominator) -> Decimal:
    """Calculate the Nash bargaining solution.

    ``O_d = sum(C_id * S_id * X_id) / sum(C_id * S_id)``

    :param actor_issues: all the actors on this issue, keyed by actor
    :param denominator: the pre-calculated (and cached) denominator, see ``calc_nbs_denominator``
    :return: Decimal, zero when the denominator is zero
    """
    numerator = nbs_math.weighted_position_sum(
        (v.position, v.salience, v.power) for v in actor_issues.values()
    )

    return nbs_math.nash_bargaining_solution(numerator, denominator)


def nbs_variance(actor_issues, nbs) -> Decimal:
    """Calculate the variance of the positions around the Nash bargaining solution.

    ``sum((X_id - O_d) ** 2) / n``

    :param actor_issues: all the actors on this issue, keyed by actor
    :param nbs: the current value of the Nash bargaining solution
    :return: the variance of positions
    """
    return stats.variance_around((ai.position for ai in actor_issues.values()), nbs)


def calc_nbs_denominator(actor_issues) -> Decimal:
    """Calculate the denominator for this issue.

    ``sum(C_id * S_id)``

    :param actor_issues: all the actors on this issue, keyed by actor
    :return: Decimal
    """
    return nbs_math.weight_sum((v.salience, v.power) for v in actor_issues.values())


# The same sum under the name the exchange-ratio functions use.
sum_salience_power = calc_nbs_denominator


def adjusted_nbs(actor_issues, updates, actor, new_position, denominator) -> Decimal:
    """Calculate the Nash bargaining solution after some actors have moved.

    :param actor_issues: all the actors on this issue, keyed by actor
    :param updates: dictionary with key (actor) and value (position)
    :param actor: the current actor
    :param new_position: the new position of the current actor
    :param denominator: Decimal, the cached denominator
    :return: Decimal, the new nash bargaining solution
    """
    positions = {v.actor: v.position for v in actor_issues.values()}

    for key, value in updates.items():
        if key in positions:  # TODO: this should not be possible  # noqa: FIX002, TD002, TD003
            positions[key] = value

    if actor not in positions:
        raise KeyError(actor)

    positions[actor] = new_position

    numerator = nbs_math.weighted_position_sum(
        (positions[v.actor], v.salience, v.power) for v in actor_issues.values()
    )

    return nbs_math.nash_bargaining_solution(numerator, denominator)


def adjusted_nbs_by_position(actor_issues, updates, actor, x_pos, new_nbs, denominator) -> Decimal:  # noqa: PLR0913
    """Calculate the shift the actor has to make for the outcome to become ``new_nbs``.

    The result is relative to ``x_pos`` (a delta, not a position): the weighted
    sum that is subtracted includes the actor itself at ``x_pos``.

    :param actor_issues: all the actors on this issue, keyed by actor
    :param updates: dictionary with key (actor) and value (position), applied after ``x_pos``
    :param actor: the actor that moves
    :param x_pos: the position the actor moves from
    :param new_nbs: the outcome to reach
    :param denominator: the cached denominator
    :return: the signed shift
    """
    positions = {key: value.position for key, value in actor_issues.items()}

    if actor not in positions:
        raise KeyError(actor)

    positions[actor] = x_pos

    for key, value in updates.items():
        if key not in positions:
            raise KeyError(key)

        positions[key] = value

    weighted_sum = nbs_math.weighted_position_sum(
        (positions[key], value.salience, value.power) for key, value in actor_issues.items()
    )

    return nbs_math.solve_position(
        target_nbs=new_nbs,
        denominator=denominator,
        known_weighted_sum=weighted_sum,
        salience=actor_issues[actor].salience,
        power=actor_issues[actor].power,
    )


def reverse_move(actor_issues, actor: base.AbstractExchangeActor, exchange_ratio) -> Decimal:
    """The move/shift is unknown and calculated by this method.
    It results the absolute delta/move.

    ``exchange_ratio * sum(c * s) / (c * s)``

    :param actor_issues: all the actors on the supply issue, keyed by actor
    :param actor: the exchange actor that moves on its supply issue
    :param exchange_ratio: the exchange ratio to realise
    :return: the move
    """
    return exchange.reverse_move(
        exchange_ratio=exchange_ratio,
        salience=actor.supply.salience,
        power=actor.supply.power,
        denominator=sum_salience_power(actor_issues),
    )


def by_exchange_ratio(supply_actor: base.AbstractExchangeActor, supply_exchange_ratio) -> Decimal:
    """Calculate the exchange ratio on the demand issue from the one on the supply issue.

    :param supply_actor: ExchangeActor
    :param supply_exchange_ratio: Decimal
    :return: Decimal.
    """
    d_actor = supply_actor.opposite_actor

    return exchange.counter_exchange_ratio(
        supply_exchange_ratio=supply_exchange_ratio,
        supplier_supply_salience=supply_actor.supply.salience,
        demander_demand_salience=d_actor.demand.salience,
        supplier_demand_salience=supply_actor.demand.salience,
        demander_supply_salience=d_actor.supply.salience,
    )


def by_absolute_move(actor_issues, s_actor: base.AbstractExchangeActor) -> Decimal:
    """Calculate the exchange ratio when the supply actor moves all the way to the demand position.

    :param actor_issues: all the actors on the supply issue, keyed by actor
    :param s_actor: the exchange actor that moves on its supply issue
    :return: the exchange ratio
    """
    d_actor = s_actor.opposite_actor

    return exchange.exchange_ratio(
        delta_x=abs(d_actor.demand.position - s_actor.supply.position),
        salience=s_actor.supply.salience,
        power=s_actor.supply.power,
        denominator=sum_salience_power(actor_issues),
    )


def exchange_ratio(delta_x, salience, power, denominator) -> Decimal:
    """Calculate the exchange ratio.

    :param delta_x: the absolute distance between the old position and the new position
    :param salience: the actor salience
    :param power:  the actor power
    :param denominator: sum(c*s) for all actors on this issue
    :return: the exchange ratio
    """
    return exchange.exchange_ratio(delta_x, salience, power, denominator)


def expected_utility(actor, demand_exchange_ratio, supply_exchange_ratio) -> Decimal:
    """Calculate the size of the utility change of an exchange actor.

    The parameter names are historical and read the wrong way round: the first
    ratio is the outcome shift on the issue the actor *supplies*, the second
    the shift on the issue it *demands*.

    :param actor: the exchange actor
    :param demand_exchange_ratio: the shift on the actor's supply issue
    :param supply_exchange_ratio: the shift on the actor's demand issue
    :return: the absolute utility change
    """
    return exchange.expected_utility(
        supply_issue_ratio=demand_exchange_ratio,
        supply_salience=actor.supply.salience,
        demand_issue_ratio=supply_exchange_ratio,
        demand_salience=actor.demand.salience,
    )


def is_gain_equal(eui, euj, threshold: float = 1e-20) -> bool:
    """:param eui: The utility gain of actor i
    :param euj: The utility gain of actor j
    :param threshold: The largest difference that still counts as equal
    :return: True when the gains are (approximately) equal
    """
    return abs(eui - euj) <= threshold


def actor_externalities(
    actor: base.Actor,
    model_ref: base.AbstractModel,
    realized: base.AbstractExchange,
) -> Decimal | int:
    """Calculate the externalities from an exchange.

    :param actor: current actor
    :param model_ref: model
    :param realized: realized exchanges
    :return: the Decimal value of the externality
    """
    actor_issues_p = model_ref.actor_issues[realized.j.supply.issue]
    actor_issues_q = model_ref.actor_issues[realized.i.supply.issue]

    if actor in actor_issues_p and actor in actor_issues_q:
        p = actor_issues_p[actor]
        q = actor_issues_q[actor]

        return exchange.externality(
            (realized.j.nbs_0, realized.j.nbs_1, p.position, p.salience),
            (realized.i.nbs_0, realized.i.nbs_1, q.position, q.salience),
        )

    return 0


def position_by_nbs(actor_issues, exchange_actor, nbs, denominator) -> Decimal:
    """Calculate the position an actor has to take for the outcome to become ``nbs``.

    ``(nbs * sum(c * s) - sum_others(c * s * x)) / (c_i * s_i)``

    Used by the Random Rate implementation.

    :param actor_issues: all the actors on this issue, keyed by actor name
    :param exchange_actor: the actor that moves
    :param nbs: the outcome to reach
    :param denominator: the cached denominator
    :return: the absolute position
    """
    others = nbs_math.weighted_position_sum(
        (actor_issue.position, actor_issue.salience, actor_issue.power)
        for actor_name, actor_issue in actor_issues.items()
        if actor_name != exchange_actor.actor_name
    )

    return nbs_math.solve_position(
        target_nbs=nbs,
        denominator=denominator,
        known_weighted_sum=others,
        salience=exchange_actor.s,
        power=exchange_actor.c,
    )


def average_and_variance(values: list) -> tuple[Decimal, Decimal] | tuple[int, int]:
    """Return the mean and the population variance of ``values``, or ``(0, 0)`` when empty."""
    return stats.average_and_variance(values)


def exchange_ratio_by_expected_utility(delta_q, sq, sp, utility=0) -> Decimal:
    """Calculate the demand exchange ratio that gives the actor the requested utility.

    :param delta_q: the supply exchange ratio
    :param sq: salience on the supply issue
    :param sp: salience on the demand issue
    :param utility: the utility the actor should end up with
    :return: the demand exchange ratio
    """
    return exchange.demand_ratio_for_utility(
        utility=utility,
        supply_exchange_ratio=delta_q,
        supply_salience=sq,
        demand_salience=sp,
    )


def new_start_position(
    salience,
    x,
    y,
    salience_weight: float = 0.4,
    fixed_weight: float = 0.1,
) -> Decimal:
    """Calculate the position an actor starts the next round with.

    :param salience: salience of the actor on the issue
    :param x: the position before the round
    :param y: the voting position
    :param salience_weight: how strongly a low salience pulls the actor toward ``y``
    :param fixed_weight: the pull toward ``y`` that every actor gets
    :return: the new start position
    """
    return exchange.new_start_position(
        salience=salience,
        position=x,
        voting_position=y,
        salience_weight=decimal.Decimal(salience_weight),
        fixed_weight=decimal.Decimal(fixed_weight),
    )
