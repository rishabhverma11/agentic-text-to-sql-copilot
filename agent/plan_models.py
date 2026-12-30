from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class LiteralFilter(BaseModel):

    model_config = ConfigDict(extra="forbid")

    column: str

    operator: Literal[
        "=", "!=", ">", "<", ">=", "<="
    ]

    value: str | int | float | bool


class PlanChoice(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: Literal["ready", "clarify"]

    metric_id: str | None = None

    filter_ids: list[str] = Field(default_factory=list)

    group_by: list[str] = Field(default_factory=list)

    select_columns: list[str] = Field(default_factory=list)

    literal_filters: list[LiteralFilter] = Field(
        default_factory=list
    )

    clarification: str = ""

    explanation: str = ""