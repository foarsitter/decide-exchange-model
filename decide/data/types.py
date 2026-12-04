from decimal import Decimal
from typing import Annotated
from typing import Any
from typing import ClassVar
from typing import Self

import pydantic
from pydantic import BaseModel
from pydantic import BeforeValidator
from pydantic import ConfigDict
from pydantic import Field
from pydantic import StringConstraints

from decide.model import base


class ValidationError(Exception):
    """One or more validation messages, keyed by the field they belong to."""

    def __init__(
        self,
        key: str = "",
        text: str = "",
        messages: dict[str, str] | None = None,
    ) -> None:
        self.messages = messages if messages is not None else {key: text}
        super().__init__(str(self))

    @classmethod
    def from_pydantic(cls, error: pydantic.ValidationError) -> Self:
        return cls(
            messages={
                str(item["loc"][0]) if item["loc"] else "": item["msg"] for item in error.errors()
            },
        )

    def __str__(self) -> str:
        return "; ".join(f"{key}: {text}" if key else text for key, text in self.messages.items())


def _blank_to_none(value: Any) -> Any:
    if isinstance(value, str) and not value.strip():
        return None
    return value


NonBlank = Annotated[str, StringConstraints(min_length=1)]
OptionalText = Annotated[str | None, BeforeValidator(_blank_to_none)]
Percentage = Annotated[Decimal, Field(ge=0, le=100)]


class CSVColumn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, allow_inf_nan=False)

    starts_with: ClassVar[str | None] = None

    @classmethod
    def csv_fields(cls) -> list[str]:
        """The fields in the order of the columns in the csv data file."""
        return list(cls.model_fields)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        try:
            return cls.model_validate(data)
        except pydantic.ValidationError as e:
            raise ValidationError.from_pydantic(e) from e


class Comment(CSVColumn):
    starts_with: ClassVar[str] = "#/"
    description: NonBlank

    def __hash__(self) -> int:
        return hash(self.description)

    def __eq__(self, other) -> bool:
        if isinstance(other, Comment):
            return self.description == other.description

        raise NotImplementedError


class IssueDescription(CSVColumn):
    starts_with: ClassVar[str] = "#O"
    description: NonBlank

    def __hash__(self) -> int:
        return hash(self.description)

    def __eq__(self, other) -> bool:
        if isinstance(other, IssueDescription):
            return self.description == other.description

        raise NotImplementedError


class PartialActor(CSVColumn):
    starts_with: ClassVar[str] = "#A"
    id: NonBlank
    fullname: str = ""
    comment: str = ""

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other) -> bool:
        if isinstance(other, str):
            return self.id == other

        if isinstance(other, PartialActor):
            return self.id == other.id

        raise NotImplementedError

    def __lt__(self, other):
        return self.id < other.id

    def as_model_object(self) -> "Actor":
        return base.Actor(self.id, self.fullname)


class Actor(PartialActor):
    power: Annotated[float, Field(ge=0, le=100)]


class PartialIssue(CSVColumn):
    """An issue as referenced in the csv data file."""

    starts_with: ClassVar[str] = "#P"
    name: NonBlank
    description: OptionalText = None

    # not part of the csv row, derived from the issue positions
    lower: Decimal | None = None
    upper: Decimal | None = None

    @classmethod
    def csv_fields(cls) -> list[str]:
        return ["name", "description"]

    def __hash__(self) -> int:
        return hash(self.name)

    def __eq__(self, other) -> bool:
        if isinstance(other, str):
            return self.name == other

        if isinstance(other, PartialIssue):
            return self.name == other.name

        raise NotImplementedError

    def __lt__(self, other):
        return self.name < other.name

    def validate_interval(self) -> None:
        if self.lower > self.upper:
            raise ValidationError(
                key="interval",
                text="lower needs to be less then upper",
            )

    def as_model_object(self) -> "Issue":
        return base.Issue(self.name, self.lower, self.upper)


class Issue(PartialIssue):
    """An issue from the InputWindow."""

    upper: float
    lower: float
    comment: str = ""


class IssuePosition(CSVColumn):
    """#M;Issue ID;position;meaning;"""

    starts_with: ClassVar[str] = "#M"
    issue: NonBlank
    position: Decimal
    description: OptionalText = None

    def __hash__(self) -> int:
        return hash(self.issue)

    def __eq__(self, other) -> bool:
        if isinstance(other, PartialIssue):
            return self.issue == other.name and self.position == other.position

        if isinstance(other, IssuePosition):
            return self.issue == other.issue and self.position == other.position
        raise NotImplementedError


class ActorIssue(CSVColumn):
    """#A;actor;issue;position;salience;power."""

    starts_with: ClassVar[str] = "#D"
    actor: NonBlank
    issue: NonBlank
    position: Decimal
    salience: Percentage
    power: Percentage
    comment: OptionalText = None

    def __str__(self) -> str:
        return str(self.actor) + "-" + str(self.issue)

    def __hash__(self) -> int:
        return hash(self.__str__())

    def __eq__(self, other) -> bool:
        if isinstance(other, PartialIssue):
            return self.__str__() == other.__str__()

        raise NotImplementedError

    def __lt__(self, other):
        return self.issue.__lt__(other.issue)

    def validate_position(self, issue: PartialIssue) -> None:
        issue.validate_interval()

        if not issue.lower <= self.position <= issue.upper:
            raise ValidationError(
                key="position",
                text=f"exceeds the issue interval of {issue.lower}-{issue.upper}",
            )
