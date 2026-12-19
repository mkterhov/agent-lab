"""The `ItemSummary` schema accepts a well-formed summary and rejects almost-right ones."""

from typing import Any

import pytest
from pydantic import ValidationError

from agent_lab.schemas import ItemSummary


def valid_item() -> dict[str, Any]:
    return {
        "title": "A made-up article about tool loops",
        "summary": "The article describes a bounded tool loop and why it stops.",
        "topics": ["agent-loop", "tool-use"],
        "claim_type": "technique",
        "evidence_label": "practitioner-report",
        "changes_practice": False,
        "changes_practice_reason": "The lab already bounds its loops the same way.",
    }


def test_item_summary_valid_dict_round_trips() -> None:
    data = valid_item()
    item = ItemSummary.model_validate(data)
    assert item.model_dump() == data
    assert ItemSummary.model_validate(item.model_dump()) == item


def test_item_summary_unknown_evidence_label_fails() -> None:
    data = valid_item() | {"evidence_label": "vendor claim"}
    with pytest.raises(ValidationError, match="evidence_label"):
        ItemSummary.model_validate(data)


def test_item_summary_unknown_claim_type_fails() -> None:
    data = valid_item() | {"claim_type": "news"}
    with pytest.raises(ValidationError, match="claim_type"):
        ItemSummary.model_validate(data)


@pytest.mark.parametrize("blank", ["", "   ", "\n"])
def test_item_summary_empty_title_fails(blank: str) -> None:
    data = valid_item() | {"title": blank}
    with pytest.raises(ValidationError, match="title"):
        ItemSummary.model_validate(data)


def test_item_summary_empty_topics_list_fails() -> None:
    data: dict[str, Any] = valid_item() | {"topics": []}
    with pytest.raises(ValidationError, match="topics"):
        ItemSummary.model_validate(data)


def test_item_summary_empty_topic_string_fails() -> None:
    data = valid_item() | {"topics": ["agent-loop", " "]}
    with pytest.raises(ValidationError, match="topics"):
        ItemSummary.model_validate(data)


def test_item_summary_missing_reason_fails() -> None:
    data = valid_item()
    del data["changes_practice_reason"]
    with pytest.raises(ValidationError, match="changes_practice_reason"):
        ItemSummary.model_validate(data)


def test_item_summary_empty_reason_fails() -> None:
    data = valid_item() | {"changes_practice_reason": ""}
    with pytest.raises(ValidationError, match="changes_practice_reason"):
        ItemSummary.model_validate(data)


def test_item_summary_extra_field_fails() -> None:
    data = valid_item() | {"confidence": 0.9}
    with pytest.raises(ValidationError, match="confidence"):
        ItemSummary.model_validate(data)


def test_item_summary_two_paragraph_summary_fails() -> None:
    data = valid_item() | {"summary": "First paragraph.\n\nSecond paragraph."}
    with pytest.raises(ValidationError, match="one paragraph"):
        ItemSummary.model_validate(data)


def test_item_summary_json_schema_lists_fields_and_closed_sets() -> None:
    schema = ItemSummary.model_json_schema()
    assert set(schema["required"]) == set(valid_item())
    assert schema["additionalProperties"] is False
    labels = schema["properties"]["evidence_label"]["enum"]
    assert labels == ["vendor-claim", "practitioner-report", "consensus", "reproduced-here"]
    assert "enum" in schema["properties"]["claim_type"]
