"""Tests for the adapters in ``decide.model.calculations``.

The formulas themselves are tested on scalars in ``decide/mathlib/tests``; the
tests here check that the domain objects are unpacked into the right arguments.
"""

import decimal
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from decide.mathlib import ZeroWeightError
from decide.model import base
from decide.model import calculations
from decide.model.equalgain import EqualGainExchange
from decide.model.equalgain import EqualGainModel
from decide.model.equalgain import UnequalGainError

D = Decimal


class TestModel:
    """Object tit populate with test data."""


@pytest.fixture
def test_model() -> TestModel:
    test = TestModel()

    a = base.Actor("a")
    b = base.Actor("b")
    c = base.Actor("c")

    p = base.Issue("p")

    test.a = base.ActorIssue(a, p, position=0, salience=1, power=1)
    test.b = base.ActorIssue(b, p, position=100, salience=1, power=1)
    test.c = base.ActorIssue(c, p, position=100, salience=1, power=1)

    test.actor_issues = {"a": test.a, "b": test.b, "c": test.c}
    test.denominator = calculations.calc_nbs_denominator(test.actor_issues)
    test.model = EqualGainModel()

    return test


@pytest.fixture
def actor_keyed_issues() -> dict[base.Actor, base.ActorIssue]:
    """The same three actors, keyed by ``Actor`` like ``AbstractModel.actor_issues`` is."""
    p = base.Issue("p")
    positions = {"a": 0, "b": 100, "c": 100}

    return {
        actor: base.ActorIssue(actor, p, position=position, salience=1, power=1)
        for actor, position in ((base.Actor(name), x) for name, x in positions.items())
    }


def exchange_actor(supply_salience, demand_salience, supply_power=1, supply_position=0):
    """Stand-in with the attributes of an exchange actor that the adapters read."""
    return SimpleNamespace(
        supply=SimpleNamespace(
            salience=D(supply_salience),
            power=D(supply_power),
            position=D(supply_position),
        ),
        demand=SimpleNamespace(salience=D(demand_salience), position=D(100)),
        opposite_actor=None,
    )


def test_calc_nbs(test_model) -> None:
    denominator = calculations.calc_nbs_denominator(
        {"a": test_model.a, "b": test_model.b},
    )

    assert (
        calculations.nash_bargaining_solution(
            {"a": test_model.a, "b": test_model.b},
            denominator,
        )
        == 50
    )
    assert calculations.nash_bargaining_solution(
        test_model.actor_issues,
        test_model.denominator,
    ) == decimal.Decimal(200) / decimal.Decimal(3)


def test_calc_nbs_without_weight_is_zero(test_model) -> None:
    for actor_issue in test_model.actor_issues.values():
        actor_issue.power = D(0)

    denominator = calculations.calc_nbs_denominator(test_model.actor_issues)

    assert denominator == 0
    assert calculations.nash_bargaining_solution(test_model.actor_issues, denominator) == 0


def test_nbs_variance(test_model) -> None:
    nbs = D(200) / D(3)

    # squared distances of 200/3, 100/3 and 100/3, averaged over the three actors
    assert calculations.nbs_variance(test_model.actor_issues, nbs) == pytest.approx(
        D(60000) / D(27),
    )


def test_calc_adjusted_nbs(test_model) -> None:
    a1 = "a"
    a2 = "b"
    a3 = "c"

    assert (
        calculations.adjusted_nbs(
            test_model.actor_issues,
            {},
            a1,
            100,
            test_model.denominator,
        )
        == 100
    )

    assert calculations.adjusted_nbs(
        test_model.actor_issues,
        {},
        a2,
        0,
        test_model.denominator,
    ) == decimal.Decimal(100) / decimal.Decimal(3)
    assert calculations.adjusted_nbs(
        test_model.actor_issues,
        {},
        a1,
        0,
        test_model.denominator,
    ) == decimal.Decimal(200) / decimal.Decimal(3)
    assert calculations.adjusted_nbs(
        test_model.actor_issues,
        {"a": 100},
        a3,
        0,
        test_model.denominator,
    ) == decimal.Decimal(200) / decimal.Decimal(3)


def test_adjusted_nbs_leaves_the_actor_issues_untouched(test_model) -> None:
    calculations.adjusted_nbs(test_model.actor_issues, {"b": 0}, "a", 100, test_model.denominator)

    assert [ai.position for ai in test_model.actor_issues.values()] == [0, 100, 100]


def test_adjusted_nbs_ignores_updates_of_unknown_actors(test_model) -> None:
    result = calculations.adjusted_nbs(
        test_model.actor_issues,
        {"unknown": 0},
        "a",
        0,
        test_model.denominator,
    )

    assert result == D(200) / D(3)


def test_adjusted_nbs_of_an_unknown_actor_fails(test_model) -> None:
    with pytest.raises(KeyError):
        calculations.adjusted_nbs(test_model.actor_issues, {}, "unknown", 0, test_model.denominator)


@pytest.mark.parametrize(
    ("updates", "x_pos", "expected_shift"),
    [
        ({}, 0, 100),  # everybody ends at 100
        ({}, 20, 80),  # the shift is relative to x_pos
        ({"b": 40}, 20, 140),  # (300 - (20 + 40 + 100)) / 1
    ],
)
def test_adjusted_nbs_by_position_returns_the_shift(
    actor_keyed_issues,
    updates,
    x_pos,
    expected_shift,
) -> None:
    actor = next(iter(actor_keyed_issues))  # the Actor object, as the models pass it
    denominator = calculations.calc_nbs_denominator(actor_keyed_issues)

    shift = calculations.adjusted_nbs_by_position(
        actor_issues=actor_keyed_issues,
        updates={base.Actor(name): position for name, position in updates.items()},
        actor=actor,
        x_pos=x_pos,
        new_nbs=100,
        denominator=denominator,
    )

    assert shift == expected_shift

    # taking that shift does move the outcome to the requested value
    assert (
        calculations.adjusted_nbs(actor_keyed_issues, updates, actor, x_pos + shift, denominator)
        == 100
    )


def test_adjusted_nbs_by_position_is_the_same_for_string_keys(test_model) -> None:
    shift = calculations.adjusted_nbs_by_position(
        test_model.actor_issues,
        {},
        "a",
        20,
        100,
        test_model.denominator,
    )

    assert shift == 80


def test_adjusted_nbs_by_position_leaves_the_actor_issues_untouched(test_model) -> None:
    calculations.adjusted_nbs_by_position(
        test_model.actor_issues,
        {"b": 0},
        "a",
        20,
        100,
        test_model.denominator,
    )

    assert [ai.position for ai in test_model.actor_issues.values()] == [0, 100, 100]


@pytest.mark.parametrize(("updates", "actor"), [({}, "unknown"), ({"unknown": 0}, "a")])
def test_adjusted_nbs_by_position_of_an_unknown_actor_fails(test_model, updates, actor) -> None:
    with pytest.raises(KeyError):
        calculations.adjusted_nbs_by_position(
            test_model.actor_issues,
            updates,
            actor,
            0,
            100,
            test_model.denominator,
        )


def test_adjusted_nbs_by_position_of_a_weightless_actor_fails(test_model) -> None:
    test_model.a.salience = D(0)

    with pytest.raises(ZeroWeightError):
        calculations.adjusted_nbs_by_position(
            test_model.actor_issues,
            {},
            "a",
            0,
            100,
            test_model.denominator,
        )


def test_by_absolute_move(sample_model) -> None:
    model = sample_model

    i = model.actors["Wcentr"]
    j = model.actors["Willems"]
    p = model.issues["tolheffing-binnenstad"]
    q = model.issues["extra-investering"]

    e = EqualGainExchange(i, j, p, q, model, groups=["a", "d"])

    dp = calculations.by_absolute_move(model.actor_issues[e.i.supply.issue], e.i)
    dq = calculations.by_exchange_ratio(e.i, dp)

    assert dp == pytest.approx(decimal.Decimal("13.15789473684210526315789474"))
    assert dq == pytest.approx(decimal.Decimal("10.38781163434903047091412743"))

    move = calculations.reverse_move(
        model.actor_issues[e.j.supply.issue],
        exchange_ratio=dq,
        actor=e.j,
    )

    assert move == pytest.approx(decimal.Decimal("61.05117364047237206589881911"))

    assert move < abs(e.i.supply.position - e.j.demand.position)

    calculations.by_absolute_move(model.actor_issues[e.j.supply.issue], e.j)
    dq_1 = calculations.by_exchange_ratio(e.j, dp)

    move_1 = calculations.reverse_move(model.actor_issues[e.i.supply.issue], e.i, dq_1)

    assert move_1 > abs(e.i.supply.position - e.j.demand.position)


def test_by_absolute_move_reads_the_supply_issue(test_model) -> None:
    supplier = exchange_actor(supply_salience=1, demand_salience=1, supply_power=1)
    supplier.opposite_actor = SimpleNamespace(demand=SimpleNamespace(position=D(60)))

    # |60 - 0| * 1 * 1 / 3
    assert calculations.by_absolute_move(test_model.actor_issues, supplier) == D(20)


def test_by_exchange_ratio() -> None:
    supplier = exchange_actor(supply_salience="0.6", demand_salience="0.3")
    demander = exchange_actor(supply_salience="0.2", demand_salience="0.4")
    supplier.opposite_actor = demander
    demander.opposite_actor = supplier

    # saliences on the supply issue sum to 1, on the demand issue to 0.5: the ratio doubles
    assert calculations.by_exchange_ratio(supplier, D(2)) == D(4)


def test_exchange_ratio() -> None:
    assert calculations.exchange_ratio(D(10), D("0.5"), D(2), D(4)) == D("2.5")


def test_expected_utility() -> None:
    actor = exchange_actor(supply_salience="0.2", demand_salience="0.6")

    # the first ratio is weighted by the supply salience, the second by the demand salience
    assert calculations.expected_utility(actor, D(5), D(1)) == D("0.4")
    assert calculations.expected_utility(actor, D(1), D(5)) == D("2.8")


@pytest.mark.parametrize(
    ("eui", "euj", "expected"),
    [
        (D(1), D(1), True),
        (D(1), D(1) + D("1e-21"), True),
        (D(1), D(1) + D("1e-19"), False),
        (D(1), D(2), False),
    ],
)
def test_is_gain_equal(eui, euj, expected) -> None:
    assert calculations.is_gain_equal(eui, euj) is expected


def test_is_gain_equal_with_a_wider_threshold() -> None:
    assert calculations.is_gain_equal(D(1), D("1.05"), threshold=0.1) is True


def test_unequal_gain_stops_the_exchange(sample_model) -> None:
    model = sample_model
    exchange = EqualGainExchange(
        model.actors["Wcentr"],
        model.actors["Willems"],
        model.issues["tolheffing-binnenstad"],
        model.issues["extra-investering"],
        model,
        groups=["a", "d"],
    )

    with (
        patch("decide.model.calculations.is_gain_equal", return_value=False),
        pytest.raises(UnequalGainError, match="Expected equal gain"),
    ):
        exchange.calculate()


def externality_scenario(actor: base.Actor):
    issue_p = base.Issue("p")
    issue_q = base.Issue("q")

    model_ref = SimpleNamespace(
        actor_issues={
            issue_p: {actor: base.ActorIssue(actor, issue_p, 100, D("0.5"), 1)},
            issue_q: {actor: base.ActorIssue(actor, issue_q, 0, D("0.2"), 1)},
        },
    )
    realized = SimpleNamespace(
        j=SimpleNamespace(supply=SimpleNamespace(issue=issue_p), nbs_0=D(50), nbs_1=D(60)),
        i=SimpleNamespace(supply=SimpleNamespace(issue=issue_q), nbs_0=D(30), nbs_1=D(40)),
    )

    return model_ref, realized


def test_actor_externalities() -> None:
    actor = base.Actor("bystander")
    model_ref, realized = externality_scenario(actor)

    # wins (50 - 40) * 0.5 on p, loses (30 - 40) * 0.2 on q
    assert calculations.actor_externalities(actor, model_ref, realized) == D(3)


def test_actor_externalities_of_an_actor_without_both_issues_is_zero() -> None:
    model_ref, realized = externality_scenario(base.Actor("bystander"))

    assert calculations.actor_externalities(base.Actor("outsider"), model_ref, realized) == 0


def test_position_by_nbs_inverts_the_nbs(test_model) -> None:
    mover = SimpleNamespace(actor_name="a", s=D(1), c=D(1))

    position = calculations.position_by_nbs(
        test_model.actor_issues,
        mover,
        nbs=D(90),
        denominator=test_model.denominator,
    )

    assert position == D(70)
    assert (
        calculations.adjusted_nbs(
            test_model.actor_issues,
            {},
            "a",
            position,
            test_model.denominator,
        )
        == 90
    )


def test_average_and_variance() -> None:
    assert calculations.average_and_variance([D(1), D(2), D(3), D(4)]) == (D("2.5"), D("1.25"))
    assert calculations.average_and_variance([]) == (0, 0)


def test_exchange_ratio_by_expected_utility() -> None:
    assert calculations.exchange_ratio_by_expected_utility(D(3), D("0.2"), D("0.6")) == D(1)
    assert calculations.exchange_ratio_by_expected_utility(
        D(3),
        D("0.2"),
        D("0.6"),
        utility=D("1.2"),
    ) == D(3)


def test_sum_salience_power(test_model) -> None:
    assert (
        calculations.sum_salience_power(
            {"a": test_model.a, "b": test_model.b, "c": test_model.c},
        )
        == 3
    )


def test_new_start_position() -> None:
    # the default weights are floats, so the result is only approximately round
    assert calculations.new_start_position(1, 0, 100) == pytest.approx(D(10))
    assert calculations.new_start_position(1, 100, 0) == pytest.approx(D(90))


def test_new_start_position_with_exact_weights() -> None:
    assert calculations.new_start_position(D("0.5"), 0, 100, D("0.4"), D("0.1")) == D(30)


@patch("decide.model.calculations.sum_salience_power")
def test_reverse_move(sum_salience_power) -> None:
    sum_salience_power.return_value = 3
    actor = MagicMock()
    actor.supply = MagicMock(salience=1, power=1)

    res = calculations.reverse_move(actor_issues=[], actor=actor, exchange_ratio=1)

    assert res == 3


def test_reverse_move_of_a_weightless_actor_fails(test_model) -> None:
    actor = exchange_actor(supply_salience=0, demand_salience=1)

    with pytest.raises(ZeroWeightError):
        calculations.reverse_move(test_model.actor_issues, actor, D(1))


def test_sum_salience_power_2() -> None:
    actor_issues = [
        base.ActorIssue(None, None, 1, 1, 1),
        base.ActorIssue(None, None, 1, 1, 1),
    ]

    mock = MagicMock()
    mock.values = MagicMock(return_value=actor_issues)

    assert mock.values() == actor_issues

    assert calculations.sum_salience_power(mock) == 2

    actor_issues.append(base.ActorIssue(None, None, 1, 1, 1))

    assert calculations.sum_salience_power(mock) == 3
