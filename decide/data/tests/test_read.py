from decimal import Decimal

import pytest

from decide import input_folder
from decide.data import reader
from decide.data import types
from decide.data.types import ValidationError


def test_cop2() -> None:
    data_file = reader.InputDataFile.open(input_folder / "cop21.csv")

    assert len(data_file.errors) == 0
    assert len(data_file.rows) == 235


def test_validation_error() -> None:
    data = [
        [types.PartialActor.starts_with, "Actor", "Actor description"],
        [types.PartialIssue.starts_with, "Issue", "Issue description"],
        [types.IssuePosition.starts_with, "Issue", 0, "Issue position description"],
        [types.IssuePosition.starts_with, "Issue", 100, "Issue position description"],
        [
            types.ActorIssue.starts_with,
            "Actor",
            "Issue",
            150,
            0.5,
            0.5,
            "Comment",
            "2",
        ],
    ]

    input_file = reader.InputDataFile()
    input_file.parse_rows(data)

    assert len(input_file.errors) == 0

    issue = input_file.issues["Issue"]

    input_file.update_issues_with_positions()

    assert issue.lower == 0
    assert issue.upper == 100

    input_file.validate_actor_issue_positions()

    assert len(input_file.errors) == 1


def test_hash() -> None:
    issue = types.PartialIssue(name="x")

    data = {issue: issue}

    assert data["x"] == issue


def test_parse_actor_issue_row() -> None:
    data = [
        types.ActorIssue.starts_with,
        "Actor",
        "Issue",
        50,
        0.5,
        0.5,
        "Comment",
        "2",
    ]
    obj = reader.csv_row_to_type(data)  # type: types.ActorIssue

    assert obj.issue == "Issue"
    assert obj.comment == "Comment 2", obj.comment


def test_parse_actor_issue_row_power_to_high() -> None:
    data = [
        types.ActorIssue.starts_with,
        "Actor",
        "Issue",
        50,
        111.5,
        100.5,
        "Comment",
        "2",
    ]

    with pytest.raises(ValidationError):
        reader.csv_row_to_type(data)  # type: types.ActorIssue


def test_parse_actor_issue_row_power_to_low() -> None:
    data = [
        types.ActorIssue.starts_with,
        "Actor",
        "Issue",
        50,
        -1.5,
        0.5,
        "Comment",
        "2",
    ]

    with pytest.raises(ValidationError):
        reader.csv_row_to_type(data)  # type: types.ActorIssue


def test_squash() -> None:
    data = ["x", "y", "z"]

    reader.squash(2, [])

    squash = reader.squash(2, data)

    assert squash[-1] == "y z", squash[-1]

    assert reader.squash(3, data) == data, reader.squash(3, data)


def test_issue_validate_interval() -> None:
    issue = types.PartialIssue(name="x", lower=0, upper=100)

    issue.validate_interval()

    with pytest.raises(ValidationError):
        issue.lower = 120
        issue.validate_interval()


def test_actor_issue_validate_position() -> None:
    issue = types.PartialIssue(name="x", lower=0, upper=100)

    actor_issue = types.ActorIssue(actor="a", issue="x", position=5, salience=1, power=1)

    actor_issue.validate_position(issue)

    with pytest.raises(ValidationError):
        actor_issue.position = 999
        actor_issue.validate_position(issue)


def test_numeric_strings_are_trimmed() -> None:
    obj = reader.csv_row_to_type(
        [types.ActorIssue.starts_with, "Actor", "Issue", " 50 ", " 1.5", "2 "],
    )

    assert obj.position == Decimal(50)
    assert obj.salience == Decimal("1.5")
    assert isinstance(obj.power, Decimal)
    assert obj.comment is None


def test_blank_optional_description_is_none() -> None:
    obj = reader.csv_row_to_type([types.PartialIssue.starts_with, " Issue ", "  "])

    assert obj.name == "Issue"
    assert obj.description is None
    assert obj.lower is None
    assert obj.upper is None


def test_blank_required_name() -> None:
    with pytest.raises(ValidationError) as error:
        reader.csv_row_to_type([types.PartialActor.starts_with, " ", "description"])

    assert "id" in error.value.messages


@pytest.mark.parametrize("value", ["nan", "inf", "", "abc"])
def test_invalid_numbers(value) -> None:
    with pytest.raises(ValidationError) as error:
        reader.csv_row_to_type([types.IssuePosition.starts_with, "Issue", value])

    assert "position" in error.value.messages


def test_input_window_types_accept_decimals() -> None:
    types.Actor.from_dict({"id": "Actor", "power": Decimal("0.5"), "comment": ""})
    types.Issue.from_dict(
        {"name": "Issue", "lower": Decimal(0), "upper": Decimal(100), "comment": ""},
    )

    with pytest.raises(ValidationError) as error:
        types.Actor.from_dict({"id": "Actor", "power": Decimal(101), "comment": ""})

    assert "power" in error.value.messages


def test_unknown_bounds_use_actor_positions() -> None:
    data = [
        [types.PartialActor.starts_with, "A", "Actor A"],
        [types.PartialActor.starts_with, "B", "Actor B"],
        [types.PartialActor.starts_with, "C", "Actor C"],
        [types.PartialIssue.starts_with, "unknown", "Issue without bounds"],
        [types.PartialIssue.starts_with, "known", "Issue with bounds"],
        [types.PartialIssue.starts_with, "empty", "Issue without positions"],
        [types.IssuePosition.starts_with, "known", "0"],
        [types.IssuePosition.starts_with, "known", "10"],
        [types.ActorIssue.starts_with, "A", "unknown", "300", "50", "50"],
        [types.ActorIssue.starts_with, "B", "unknown", "-100", "50", "50"],
        [types.ActorIssue.starts_with, "C", "unknown", "100", "50", "50"],
        [types.ActorIssue.starts_with, "A", "known", "5", "50", "50"],
    ]

    data_file = reader.InputDataFile.open_reader(data)

    assert data_file.is_valid, data_file.errors

    assert data_file.issues["unknown"].lower == Decimal(-100)
    assert data_file.issues["unknown"].upper == Decimal(300)

    assert data_file.issues["known"].lower == Decimal(0)
    assert data_file.issues["known"].upper == Decimal(10)

    assert data_file.issues["empty"].lower == 0
    assert data_file.issues["empty"].upper == 100

    issue = data_file.issues["unknown"].as_model_object()

    assert issue.normalize(Decimal(-100)) == 0
    assert issue.normalize(Decimal(100)) == 50
    assert issue.normalize(Decimal(300)) == 100


@pytest.mark.parametrize(
    ("issue", "lower", "upper"),
    [
        # bounds from the #M rows
        ("AOW", "0", "100"),
        ("zorg", "0", "100"),
        ("vreemd", "0", "100"),
        ("zekerheid", "0", "100"),
        ("Europa", "0", "100"),
        # no #M rows, bounds from the lowest and highest actor position
        ("onderwijs", "0", "3.8"),
        ("milieubelasting", "-0.5", "18"),
        ("milieuuitgaven", "0", "2.4"),
        ("defensieuitgaven", "-1", "3"),
        ("nivelering", "-14.4", "2.1"),
        ("Groningsgas", "12", "24"),
    ],
)
def test_nl_verkiezingen_2017_bounds(issue, lower, upper) -> None:
    data_file = reader.InputDataFile.open(input_folder / "NL_verkiezingen_2017.txt")

    assert data_file.is_valid, data_file.errors
    assert len(data_file.issues) == 11
    assert len(data_file.actor_issues) == 121

    assert data_file.issues[issue].lower == Decimal(lower)
    assert data_file.issues[issue].upper == Decimal(upper)

    # the positions of every actor are normalized between 0 and 100
    model_issue = data_file.issues[issue].as_model_object()
    positions = [
        model_issue.normalize(actor_issue.position)
        for actor_issue in data_file.actor_issues.values()
        if actor_issue.issue == issue
    ]

    assert len(positions) == 11
    assert min(positions) == 0
    assert max(positions) == pytest.approx(100)
    assert all(0 <= position <= 100 for position in positions)
