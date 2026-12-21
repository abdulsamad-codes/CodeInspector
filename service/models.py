"""The shapes of requests sent to the API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from codeinspector.rules import RULES

Text = Field(max_length=500)


class Strict(BaseModel):
    """Refuse fields that are not listed, such as source code."""

    model_config = ConfigDict(extra="forbid")


class LinkRequest(Strict):
    url: str = Field(min_length=1, max_length=300)


class Failure(Strict):
    path: str = Text
    line: int | None
    message: str = Text


class FindingModel(Failure):
    rule: Literal[tuple(RULES)]
    category: Literal["pep8", "course", "completeness", "defensive"]
    suggestion: str = Text


class Score(Strict):
    score: int = Field(ge=0, le=100)
    penalty: int = Field(ge=0)
    lines: int = Field(ge=0)


class Scores(Strict):
    pep8: Score | None
    course: Score | None
    completeness: Score | None
    defensive: Score | None = None
    overall: int | None = Field(ge=0, le=100)


class ReportModel(Strict):
    version: Literal[1]
    name: str = Field(max_length=200)
    files: int = Field(ge=0)
    lines: int = Field(ge=0)
    incomplete: bool
    disabled: list[Literal[tuple(RULES)]] = Field(max_length=len(RULES))
    findings: list[FindingModel] = Field(max_length=5000)
    failures: list[Failure] = Field(max_length=1000)
    scores: Scores
    grade: Literal["A", "B", "C", "D", "F"] | None
