"""The journal site: content validation, rendering safety, and the real repo's journal."""

import datetime as dt
from pathlib import Path
from xml.etree import ElementTree

import pytest

from agent_lab.site import SiteError, build, render_markdown

ROOT = Path(__file__).resolve().parents[1]
TODAY = dt.date(2026, 12, 19)

SITE_YAML = """\
title: Test Lab
tagline: Half human, half agents.
base_url: /
site_url: https://example.test
current_stage: "Stage 0"
authors:
  human: {name: Human, kind: human}
  scout: {name: Scout, kind: agent}
"""


def post(
    title: str, date: str, kind: str = "briefing", authors: str = "[scout]", extra: str = ""
) -> str:
    front = f'title: "{title}"\ndate: {date}\nkind: {kind}\nauthors: {authors}\n{extra}'
    return f"---\n{front}---\n\nBody of {title}.\n"


@pytest.fixture
def lab(tmp_path: Path) -> Path:
    (tmp_path / "site.yaml").write_text(SITE_YAML)
    journal = tmp_path / "journal"
    journal.mkdir()
    (journal / "2026-12-18-briefing.md").write_text(post("Older briefing", "2026-12-18"))
    (journal / "2026-12-19-note.md").write_text(post("Human note", "2026-12-19", "note", "[human]"))
    (journal / "2026-12-19-draft.md").write_text(
        post("Secret draft", "2026-12-19", extra="draft: true\n")
    )
    (journal / "README.md").write_text("Not a post.\n")
    practices = tmp_path / "documentation" / "practices"
    practices.mkdir(parents=True)
    (practices / "README.md").write_text("# Practices\n")
    (practices / "old-advice.md").write_text(
        "# Old advice\n\n- **As of:** 2026-09-01\n- **Stale after:** 2026-10-01\n\nText.\n"
    )
    return tmp_path


def test_builds_index_posts_notes_and_feed(lab: Path) -> None:
    out = lab / "site"
    stats = build(lab, out, TODAY, env={})

    assert (stats.posts, stats.days, stats.human, stats.agent) == (2, 2, 1, 1)
    index = (out / "index.html").read_text()
    assert index.index("Human note") < index.index("Older briefing"), "newest first"
    assert "Secret draft" not in index
    assert (out / "posts" / "2026-12-18-briefing.html").exists()
    assert not (out / "posts" / "README.html").exists()
    assert "stale since 2026-10-01" in (out / "practices" / "index.html").read_text()
    assert "practice note past the stale-after date" in index

    feed = ElementTree.parse(out / "feed.xml")
    links = [item.findtext("link") for item in feed.iter("item")]
    assert links == [
        "https://example.test/posts/2026-12-19-note.html",
        "https://example.test/posts/2026-12-18-briefing.html",
    ]


def test_environment_overrides_base_url_for_github_pages(lab: Path) -> None:
    out = lab / "site"
    build(lab, out, TODAY, env={"SITE_BASE_URL": "/agent-lab", "SITE_URL": "https://me.github.io"})
    assert 'href="/agent-lab/style.css"' in (out / "index.html").read_text()
    assert "https://me.github.io/agent-lab/posts/" in (out / "feed.xml").read_text()


@pytest.mark.parametrize(
    ("front_matter", "message"),
    [
        ("authors: [stranger]", "unknown authors"),
        ("kind: rumour", "unknown kind"),
    ],
)
def test_invalid_posts_fail_the_build(lab: Path, front_matter: str, message: str) -> None:
    key = front_matter.split(":")[0]
    text = post("Bad", "2026-12-19").replace(
        next(line for line in post("Bad", "2026-12-19").splitlines() if line.startswith(key)),
        front_matter,
    )
    (lab / "journal" / "2026-12-19-bad.md").write_text(text)
    with pytest.raises(SiteError, match=message):
        build(lab, lab / "site", TODAY, env={})


def test_post_without_front_matter_fails(lab: Path) -> None:
    (lab / "journal" / "2026-12-19-bare.md").write_text("# Just markdown\n")
    with pytest.raises(SiteError, match="missing front matter"):
        build(lab, lab / "site", TODAY, env={})


def test_refuses_to_delete_a_folder_it_did_not_create(lab: Path) -> None:
    out = lab / "precious"
    out.mkdir()
    (out / "keep.txt").write_text("mine")
    with pytest.raises(SiteError, match="not deleting"):
        build(lab, out, TODAY, env={})
    assert (out / "keep.txt").exists()


def test_raw_html_from_fetched_content_is_escaped() -> None:
    html = render_markdown(
        'Hello <script>alert("x")</script>\n\n<iframe src="https://evil.test"></iframe>\n'
    )
    assert "<script>" not in html
    assert "<iframe" not in html
    assert "&lt;script&gt;" in html


@pytest.mark.parametrize(
    "url",
    ["javascript:alert(1)", "JaVaScRiPt:alert(1)", "java\tscript:alert(1)", "data:text/html,x"],
)
def test_unsafe_link_schemes_are_removed(url: str) -> None:
    html = render_markdown(f"[click]({url}) ![img]({url})")
    assert "href" not in html
    assert "src" not in html
    assert "click" in html


def test_safe_links_are_kept() -> None:
    html = render_markdown("[docs](https://example.test/a) [post](../posts/x.html) [top](#top)")
    assert html.count("href=") == 3


def test_real_journal_builds(tmp_path: Path) -> None:
    """Every post in this repo must be valid, so a malformed post fails make check."""
    stats = build(ROOT, tmp_path / "site", TODAY, env={})
    assert stats.posts >= 1


def test_concept_notes_render_and_are_listed(lab: Path) -> None:
    concepts = lab / "documentation" / "concepts"
    concepts.mkdir()
    (concepts / "README.md").write_text("# Concepts\n")
    (concepts / "agent-loop.md").write_text("# The agent loop\n\nCall, run tools, repeat.\n")
    out = lab / "site"
    build(lab, out, TODAY, env={})

    page = (out / "concepts" / "agent-loop.html").read_text()
    assert "The agent loop" in page
    assert "Call, run tools, repeat." in page
    assert not (out / "concepts" / "README.html").exists()
    listing = (out / "concepts" / "index.html").read_text()
    assert 'href="/concepts/agent-loop.html">The agent loop</a>' in listing


def test_post_page_shows_each_author_with_their_kind(lab: Path) -> None:
    (lab / "journal" / "2026-12-19-pair.md").write_text(
        post("Written together", "2026-12-19", "note", "[human, scout]")
    )
    out = lab / "site"
    build(lab, out, TODAY, env={})

    page = (out / "posts" / "2026-12-19-pair.html").read_text()
    byline = page[page.index('<p class="byline">') :]
    byline = byline[: byline.index("</p>")]
    assert '<span class="author author-human">Human</span>' in byline
    assert '<span class="author author-agent">Scout</span>' in byline
    assert byline.index("Human") < byline.index("Scout"), "front matter order is kept"


SCRIPT = '<script>alert("x")</script>'


def _between(text: str, start: str, end: str) -> str:
    """The text between the first `start` and the next `end`, so asserts target one place."""
    begin = text.index(start) + len(start)
    return text[begin : text.index(end, begin)]


def test_script_in_title_and_summary_is_escaped_everywhere(lab: Path) -> None:
    (lab / "journal" / "2026-12-19-evil.md").write_text(
        f"---\ntitle: '{SCRIPT} title'\ndate: 2026-12-19\nkind: briefing\n"
        f"authors: [scout]\nsummary: '{SCRIPT} summary'\n---\n\nBody.\n"
    )
    out = lab / "site"
    build(lab, out, TODAY, env={})
    escaped = "&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;"

    page = (out / "posts" / "2026-12-19-evil.html").read_text()
    assert _between(page, '<article class="post">', "</article>").count("<script") == 0
    assert _between(page, "<h1>", "</h1>") == f"{escaped} title"
    assert _between(page, "<title>", "</title>").startswith(f"{escaped} title")

    index = (out / "index.html").read_text()
    card = _between(index, 'href="/posts/2026-12-19-evil.html">', "</article>")
    assert card.startswith(f"{escaped} title</a>")
    assert f'<p class="summary">{escaped} summary</p>' in card
    assert "<script" not in card

    feed = ElementTree.parse(out / "feed.xml")
    item = next(i for i in feed.iter("item") if "evil" in (i.findtext("link") or ""))
    assert [child.tag for child in item] == ["title", "link", "guid", "pubDate", "description"]
    assert item.findtext("title") == f"{SCRIPT} title"
    assert item.findtext("description") == f"{SCRIPT} summary"


@pytest.mark.parametrize(
    "url",
    ["vbscript:msgbox(1)", "VBScript:msgbox(1)", "file:///etc/passwd", "FILE:///C:/x"],
)
def test_vbscript_and_file_links_are_removed(url: str) -> None:
    html = render_markdown(f"[click]({url}) ![img]({url})")
    assert "href" not in html
    assert "src" not in html
    assert "click" in html


@pytest.mark.parametrize("field", ["title", "date", "kind", "authors"])
def test_post_missing_a_required_field_names_it(lab: Path, field: str) -> None:
    text = post("Bad", "2026-12-19")
    text = "".join(line for line in text.splitlines(True) if not line.startswith(f"{field}:"))
    (lab / "journal" / "2026-12-19-bad.md").write_text(text)
    with pytest.raises(SiteError, match=f"missing '{field}'"):
        build(lab, lab / "site", TODAY, env={})


@pytest.mark.parametrize("date", ["yesterday", "2026-13-45", "19/12/2026"])
def test_post_with_invalid_date_fails(lab: Path, date: str) -> None:
    (lab / "journal" / "2026-12-19-bad.md").write_text(post("Bad", date))
    with pytest.raises(SiteError, match="invalid date"):
        build(lab, lab / "site", TODAY, env={})
