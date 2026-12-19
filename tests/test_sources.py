"""Guards the hand-edited source list the radar and /brief depend on."""

from pathlib import Path
from typing import Any

import yaml

KINDS = {"blog", "docs", "changelog", "papers", "video", "forum", "newsletter"}
ROOT = Path(__file__).resolve().parents[1]


def load_sources() -> list[dict[str, Any]]:
    data = yaml.safe_load((ROOT / "sources.yaml").read_text())
    sources: list[dict[str, Any]] = data["sources"]
    return sources


def test_sources_have_required_fields_and_known_kinds() -> None:
    for source in load_sources():
        assert {"id", "name", "kind", "url"} <= source.keys(), source
        assert source["kind"] in KINDS, source
        assert str(source["url"]).startswith("https://"), source


def test_source_ids_are_unique() -> None:
    ids = [s["id"] for s in load_sources()]
    assert len(ids) == len(set(ids))
