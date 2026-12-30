from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GlossaryEntry(StrictModel):

    id: str
    term: str
    definition: str
    synonyms: list[str]
    tables: list[str]
    assumptions: list[str]


class FilterRule(StrictModel):

    column: str
    value: str | int | float | bool


class SemanticRule(StrictModel):

    id: str
    name: str

    kind: Literal["metric", "filter"]

    table: str
    column: str | None

    aggregation: Literal[
        "SUM", "COUNT", "AVG"
    ] | None

    filters: list[FilterRule]

    date_column: str | None

    assumptions: list[str]


class KnowledgeDraft(StrictModel):

    business_glossary: list[GlossaryEntry]

    semantic_layer: list[SemanticRule]