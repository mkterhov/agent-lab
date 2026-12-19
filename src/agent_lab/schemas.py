"""Schemas for the radar's model output.

`ItemSummary` is the contract between the radar and the model: the model is asked to
produce one, and its answer counts only if it validates here. Anything the rest of the
radar reads from a summary is guaranteed by this class, so no other code has to re-check
the model's output.

The schema is deliberately strict:

- closed `Literal` sets for categories, so an almost-right value ("vendor claim" instead
  of `vendor-claim`) fails loudly at the boundary instead of quietly creating a new
  category downstream;
- `extra="forbid"`, so a field the model invents is an error, not silently dropped;
- non-empty strings and lists, so "the model answered" means it actually said something.

`ItemSummary.model_json_schema()` is the same contract in JSON Schema form, which a later
task passes to the API for structured outputs.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
"""A string with at least one non-whitespace character; surrounding whitespace is removed."""

ClaimType = Literal["announcement", "technique", "measurement", "opinion", "incident"]
"""What kind of claim an item mainly makes.

- `announcement`: something new exists (a model, product, feature, price or API change).
- `technique`: a way of doing something (a method, pattern or how-to).
- `measurement`: results of a benchmark, eval or experiment.
- `opinion`: an argument, prediction or position, without new measurements.
- `incident`: something broke or was withdrawn (outage, security issue, deprecation).
"""

EvidenceLabel = Literal["vendor-claim", "practitioner-report", "consensus", "reproduced-here"]
"""The lab's evidence labels, as defined in `AGENTS.md` ("Freshness and evidence")."""


class ItemSummary(BaseModel):
    """A structured summary of one article, as the model must return it.

    `claim_type` is one of `announcement`, `technique`, `measurement`, `opinion`,
    `incident` (see `ClaimType`). `evidence_label` is one of the lab's four labels (see
    `EvidenceLabel`). `changes_practice` is the Scout's key question, "does this change
    what we do?", and `changes_practice_reason` must always explain the answer, because
    a bare yes or no can't be checked by a human.
    """

    model_config = ConfigDict(extra="forbid")

    title: NonEmptyStr
    summary: NonEmptyStr = Field(description="One paragraph: no blank lines.")
    topics: list[NonEmptyStr] = Field(min_length=1)
    claim_type: ClaimType
    evidence_label: EvidenceLabel
    changes_practice: bool
    changes_practice_reason: NonEmptyStr

    @field_validator("summary")
    @classmethod
    def _one_paragraph(cls, value: str) -> str:
        """Reject a summary with a blank line in it, which would make it two paragraphs."""
        lines = value.splitlines()
        if any(not line.strip() for line in lines):
            raise ValueError("summary must be one paragraph (no blank lines)")
        return value
