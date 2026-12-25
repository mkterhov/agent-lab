"""The journal site: content validation, rendering safety, and the real repo's journal."""

import datetime as dt
import re
from pathlib import Path
from xml.etree import ElementTree

import markdown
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
    log = (out / "log.html").read_text()
    assert log.index("Human note") < log.index("Older briefing"), "newest first"
    assert "Secret draft" not in log
    assert (out / "posts" / "2026-12-18-briefing.html").exists()
    assert not (out / "posts" / "README.html").exists()
    assert "stale since 2026-10-01" in (out / "practices" / "index.html").read_text()
    assert "practice note past the stale-after date" in (out / "index.html").read_text()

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

    log = (out / "log.html").read_text()
    card = _between(log, 'href="/posts/2026-12-19-evil.html">', "</article>")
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


# --- Book sections ---------------------------------------------------------------------


def section(
    title: str, piece: int, chapter: int, order: int, authors: str = "[scout]", body: str = ""
) -> str:
    front = (
        f'title: "{title}"\npiece: {piece}\nchapter: {chapter}\norder: {order}\n'
        f'question: "What is {title}?"\nas_of: 2026-12-19\nrevised: [2026-12-19]\n'
        f"authors: {authors}\n"
    )
    return f"---\n{front}---\n\n{body or f'Body of {title}.'}\n"


# Every section must answer an outline entry, in the outline's order; "What is Evil?" is
# for the escaping test, which adds a section after Context.
BOOK_OUTLINE = """\
# Outline

- What is Reading? · planned
- What is The loop? · planned
- What is Context? · planned
- What is Evil? · planned
"""


@pytest.fixture
def book(lab: Path) -> Path:
    """Three sections written out of order, plus the files that are not sections."""
    directory = lab / "book"
    directory.mkdir()
    (directory / "loop.md").write_text(section("The loop", 1, 1, 1))
    (directory / "reading.md").write_text(section("Reading", 0, 0, 1))
    (directory / "context.md").write_text(section("Context", 1, 1, 2))
    (directory / "outline.md").write_text(BOOK_OUTLINE)
    (directory / "glossary.md").write_text("# Glossary\n")
    (directory / "README.md").write_text("# Book\n")
    return lab


def _nav_link(page: str, rel: str) -> str | None:
    """The href of the previous or next link in the section's nav, or None if absent."""
    nav = _between(page, '<nav class="section-nav">', "</nav>")
    marker = f'rel="{rel}" href="'
    if marker not in nav:
        return None
    return _between(nav, marker, '"')


def test_book_sections_render_in_outline_order_with_previous_and_next(book: Path) -> None:
    out = book / "site"
    build(book, out, TODAY, env={})

    slugs = ("reading", "loop", "context")
    pages = {slug: (out / "book" / f"{slug}.html").read_text() for slug in slugs}
    assert _nav_link(pages["reading"], "prev") is None, "first section has no previous"
    assert _nav_link(pages["reading"], "next") == "/book/loop.html"
    assert _nav_link(pages["loop"], "prev") == "/book/reading.html"
    assert _nav_link(pages["loop"], "next") == "/book/context.html"
    assert _nav_link(pages["context"], "prev") == "/book/loop.html"
    assert _nav_link(pages["context"], "next") is None, "last section has no next"
    assert "What is The loop?" in pages["loop"]
    assert "Body of The loop." in pages["loop"]


def test_book_skips_outline_glossary_and_readme(book: Path) -> None:
    out = book / "site"
    build(book, out, TODAY, env={})
    # glossary.html is the glossary page, not a section; the glossary tests check that.
    assert sorted(p.name for p in (out / "book").iterdir()) == [
        "context.html",
        "glossary.html",
        "index.html",
        "loop.html",
        "reading.html",
    ]


def test_book_with_only_an_outline_builds(lab: Path) -> None:
    (lab / "book").mkdir()
    (lab / "book" / "outline.md").write_text("# Outline\n")
    build(lab, lab / "site", TODAY, env={})


def test_book_section_without_front_matter_names_the_file(book: Path) -> None:
    (book / "book" / "bare.md").write_text("# Just markdown\n")
    with pytest.raises(SiteError, match=r"bare\.md: missing front matter"):
        build(book, book / "site", TODAY, env={})


@pytest.mark.parametrize(
    "field", ["title", "piece", "chapter", "order", "question", "as_of", "revised", "authors"]
)
def test_book_section_missing_a_required_field_names_file_and_field(book: Path, field: str) -> None:
    text = section("Bad", 1, 1, 3)
    text = "".join(line for line in text.splitlines(True) if not line.startswith(f"{field}:"))
    (book / "book" / "bad.md").write_text(text)
    with pytest.raises(SiteError, match=rf"bad\.md: missing '{field}'"):
        build(book, book / "site", TODAY, env={})


def test_book_section_with_unknown_author_names_file_and_field(book: Path) -> None:
    (book / "book" / "bad.md").write_text(section("Bad", 1, 1, 3, authors="[stranger]"))
    with pytest.raises(SiteError, match=r"bad\.md: unknown authors \['stranger'\] in 'authors'"):
        build(book, book / "site", TODAY, env={})


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("piece: 1", "piece: one", "piece"),
        ("order: 3", "order: true", "order"),
        ("revised: [2026-12-19]", "revised: 2026-12-19", "revised"),
        ("as_of: 2026-12-19", "as_of: soon", "as_of"),
        ('title: "Bad"', "title:", "title"),
        ('question: "What is Bad?"', 'question: ""', "question"),
    ],
)
def test_book_section_with_a_bad_value_names_file_and_field(
    book: Path, old: str, new: str, field: str
) -> None:
    (book / "book" / "bad.md").write_text(section("Bad", 1, 1, 3).replace(old, new))
    with pytest.raises(SiteError, match=rf"bad\.md: .*'{field}'"):
        build(book, book / "site", TODAY, env={})


def test_book_section_body_is_escaped(book: Path) -> None:
    (book / "book" / "evil.md").write_text(section("Evil", 1, 2, 1, body=SCRIPT))
    out = book / "site"
    build(book, out, TODAY, env={})
    page = (out / "book" / "evil.html").read_text()
    assert "<script" not in page
    assert "&lt;script&gt;" in page


# --- Book index ------------------------------------------------------------------------

OUTLINE = """\
# Outline

An intro paragraph the index does not show.

## Front matter (Stage 0)

- How do I read this book? · planned
- What is The loop? · planned

## Piece I: Using it

### 1. How it works (Stage 1)
- What does the model see? · planned
- Is <script>alert("x")</script> escaped? · planned

## Piece III: Later

Not outlined yet.
"""


@pytest.fixture
def outlined(lab: Path) -> Path:
    """An outline with four entries, and one section whose question matches the second."""
    directory = lab / "book"
    directory.mkdir()
    (directory / "outline.md").write_text(OUTLINE)
    (directory / "loop.md").write_text(section("The loop", 0, 0, 1))
    return lab


def _book_index(lab: Path) -> str:
    out = lab / "site"
    build(lab, out, TODAY, env={})
    page = (out / "book" / "index.html").read_text()
    return _between(page, "<main>", "</main>")


def test_book_index_lists_every_heading_and_entry_in_order(outlined: Path) -> None:
    page = _book_index(outlined)
    expected = [
        "Front matter (Stage 0)",
        "How do I read this book?",
        "What is The loop?",
        "Piece I: Using it",
        "1. How it works (Stage 1)",
        "What does the model see?",
        "Is &lt;script&gt;",
        "Piece III: Later",
    ]
    positions = [page.index(text) for text in expected]
    assert positions == sorted(positions)
    assert "· planned" not in page, "the planned suffix is replaced by the written status"
    assert "An intro paragraph" not in page
    assert "<h2>Piece I: Using it</h2>" in page
    assert "<h3>1. How it works (Stage 1)</h3>" in page


def test_book_index_links_the_written_entry_to_its_page(outlined: Path) -> None:
    page = _book_index(outlined)
    assert '<a href="/book/loop.html">What is The loop?</a>' in page
    assert page.count('href="/book/') == 1, "only the written entry links"


def test_book_index_marks_the_other_entries_as_not_written_yet(outlined: Path) -> None:
    page = _book_index(outlined)
    entries = re.findall(r"<li[^>]*>(.*?)</li>", page, re.DOTALL)
    assert len(entries) == 4
    unwritten = [entry for entry in entries if "loop.html" not in entry]
    assert len(unwritten) == 3
    assert all("not written yet" in entry for entry in unwritten)
    written = next(entry for entry in entries if "loop.html" in entry)
    assert "not written yet" not in written


def test_book_index_escapes_html_in_outline_text(outlined: Path) -> None:
    page = _book_index(outlined)
    assert "<script" not in page
    assert "Is &lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt; escaped?" in page


def test_book_index_without_an_outline_still_builds(lab: Path) -> None:
    page = _book_index(lab)
    assert "No outline yet." in page


def test_book_index_keeps_entries_before_the_first_heading(lab: Path) -> None:
    (lab / "book").mkdir()
    (lab / "book" / "outline.md").write_text("# Outline\n\n- An early question? · planned\n")
    page = _book_index(lab)
    assert "An early question?" in page
    assert "not written yet" in page


def test_book_index_rejects_a_section_named_index(outlined: Path) -> None:
    (outlined / "book" / "index.md").write_text(section("Index", 0, 0, 2))
    with pytest.raises(SiteError, match=r"index\.md"):
        build(outlined, outlined / "site", TODAY, env={})


def test_book_index_is_linked_from_the_site_navigation(outlined: Path) -> None:
    build(outlined, outlined / "site", TODAY, env={})
    for page in ("index.html", "book/index.html", "book/loop.html"):
        nav = _between((outlined / "site" / page).read_text(), "<nav>", "</nav>")
        assert 'href="/book/"' in nav, page


def test_book_index_of_the_real_repo_builds(tmp_path: Path) -> None:
    build(ROOT, tmp_path / "site", TODAY, env={})
    page = (tmp_path / "site" / "book" / "index.html").read_text()
    assert "Piece I: Using Claude Code expertly" in page
    assert "How do I read this book?" in page


# --- Sections tied to the outline ------------------------------------------------------


def test_outline_rejects_a_section_whose_question_is_not_in_it(book: Path) -> None:
    (book / "book" / "stray.md").write_text(section("Stray", 1, 1, 3))
    with pytest.raises(SiteError, match=r"stray\.md: question 'What is Stray\?' matches no entry"):
        build(book, book / "site", TODAY, env={})


def test_outline_rejects_sections_in_the_reverse_of_its_order(book: Path) -> None:
    # The outline lists The loop before Context; the front matter puts Context first.
    (book / "book" / "loop.md").write_text(section("The loop", 1, 1, 2))
    (book / "book" / "context.md").write_text(section("Context", 1, 1, 1))
    with pytest.raises(SiteError, match=r"context\.md.*loop\.md") as error:
        build(book, book / "site", TODAY, env={})
    assert "outline" in str(error.value)


def test_outline_compares_relative_order_not_chapter_numbers(book: Path) -> None:
    # Chapter numbers far apart and unrelated to the outline's headings still agree in order.
    (book / "book" / "loop.md").write_text(section("The loop", 3, 40, 7))
    (book / "book" / "context.md").write_text(section("Context", 3, 41, 1))
    build(book, book / "site", TODAY, env={})


def test_outline_agreeing_sections_build_with_previous_and_next(book: Path) -> None:
    out = book / "site"
    build(book, out, TODAY, env={})
    loop = (out / "book" / "loop.html").read_text()
    assert _nav_link(loop, "prev") == "/book/reading.html"
    assert _nav_link(loop, "next") == "/book/context.html"


def test_outline_with_entries_and_no_sections_builds(lab: Path) -> None:
    (lab / "book").mkdir()
    (lab / "book" / "outline.md").write_text(OUTLINE)
    build(lab, lab / "site", TODAY, env={})


def test_outline_rejects_sections_when_there_is_no_outline(lab: Path) -> None:
    (lab / "book").mkdir()
    (lab / "book" / "loop.md").write_text(section("The loop", 0, 0, 1))
    message = r"loop\.md: question 'What is The loop\?' matches no entry"
    with pytest.raises(SiteError, match=message):
        build(lab, lab / "site", TODAY, env={})


def test_outline_of_the_real_repo_matches_its_sections(tmp_path: Path) -> None:
    build(ROOT, tmp_path / "site", TODAY, env={})
    assert (tmp_path / "site" / "book" / "how-to-read-this-book.html").exists()


# --- Glossary --------------------------------------------------------------------------

GLOSSARY = """\
# Glossary

Terms the book uses.

- **Treeprocessor**: a step that runs on the parsed page tree.
- **Callout**: a labelled blockquote.
"""


def _glossary_page(lab: Path) -> str:
    out = lab / "site"
    build(lab, out, TODAY, env={})
    return (out / "book" / "glossary.html").read_text()


def test_glossary_renders_to_its_own_page_with_its_terms(book: Path) -> None:
    (book / "book" / "glossary.md").write_text(GLOSSARY)
    page = _between(_glossary_page(book), "<main>", "</main>")
    assert "<h1>Glossary</h1>" in page
    assert "<strong>Treeprocessor</strong>: a step that runs on the parsed page tree." in page
    assert "<strong>Callout</strong>: a labelled blockquote." in page
    assert page.count("<h1>") == 1, "the '# Glossary' heading becomes the title, not a repeat"


def test_glossary_is_not_loaded_as_a_section(book: Path) -> None:
    (book / "book" / "glossary.md").write_text(GLOSSARY)
    page = _glossary_page(book)
    assert 'class="section-nav"' not in page
    reading = (book / "site" / "book" / "reading.html").read_text()
    assert _nav_link(reading, "next") == "/book/loop.html", "glossary is not in reading order"


def test_glossary_escapes_script_and_strips_javascript_links(book: Path) -> None:
    (book / "book" / "glossary.md").write_text(
        f"# Glossary\n\n- **Evil**: {SCRIPT} and [a link](javascript:alert(1)).\n"
    )
    page = _glossary_page(book)
    assert "<script" not in page
    assert "&lt;script&gt;" in page
    assert "javascript:" not in page
    assert "a link" in page


def test_glossary_is_linked_from_the_book_index(book: Path) -> None:
    build(book, book / "site", TODAY, env={})
    page = _between((book / "site" / "book" / "index.html").read_text(), "<main>", "</main>")
    assert 'href="/book/glossary.html"' in page


def test_glossary_is_linked_from_every_section_page(book: Path) -> None:
    build(book, book / "site", TODAY, env={})
    for slug in ("reading", "loop", "context"):
        page = (book / "site" / "book" / f"{slug}.html").read_text()
        assert 'href="/book/glossary.html"' in _between(page, "<main>", "</main>"), slug


def test_glossary_missing_still_builds_without_a_glossary_link(book: Path) -> None:
    (book / "book" / "glossary.md").unlink()
    out = book / "site"
    build(book, out, TODAY, env={})
    assert not (out / "book" / "glossary.html").exists()
    for page in ("index.html", "reading.html", "loop.html", "context.html"):
        assert "glossary.html" not in (out / "book" / page).read_text(), page


def test_glossary_of_the_real_repo_renders(tmp_path: Path) -> None:
    build(ROOT, tmp_path / "site", TODAY, env={})
    page = (tmp_path / "site" / "book" / "glossary.html").read_text()
    assert "<h1>Glossary</h1>" in page
    assert "<strong>Treeprocessor</strong>" in page
    index = (tmp_path / "site" / "book" / "index.html").read_text()
    assert 'href="/book/glossary.html"' in index


# The real outline's appendix names the glossary by its file, not by a question.
GLOSSARY_OUTLINE = OUTLINE + "\n## Appendices\n\n- Glossary (`book/glossary.md`)\n"


@pytest.fixture
def glossary_outlined(outlined: Path) -> Path:
    """The book-index outline with a glossary appendix entry, and a glossary file."""
    (outlined / "book" / "outline.md").write_text(GLOSSARY_OUTLINE)
    (outlined / "book" / "glossary.md").write_text(GLOSSARY)
    return outlined


def _outline_entries(main: str) -> list[str]:
    """The inner HTML of each outline entry on the book index's main content."""
    return [entry.strip() for entry in re.findall(r"<li[^>]*>(.*?)</li>", main, re.DOTALL)]


def test_book_index_glossary_entry_links_to_the_glossary_page(glossary_outlined: Path) -> None:
    entries = _outline_entries(_book_index(glossary_outlined))
    glossary = [entry for entry in entries if "Glossary" in entry]
    assert len(glossary) == 1
    assert '<a href="/book/glossary.html">' in glossary[0]
    assert "not written yet" not in glossary[0]


def test_book_index_glossary_entry_without_a_glossary_is_not_written_yet(
    glossary_outlined: Path,
) -> None:
    (glossary_outlined / "book" / "glossary.md").unlink()
    entries = _outline_entries(_book_index(glossary_outlined))
    glossary = [entry for entry in entries if "Glossary" in entry]
    assert len(glossary) == 1
    assert "not written yet" in glossary[0]
    assert "href" not in glossary[0]


def test_book_index_glossary_entry_leaves_the_other_entries_unchanged(
    glossary_outlined: Path,
) -> None:
    entries = _outline_entries(_book_index(glossary_outlined))
    assert len(entries) == 5
    others = [entry for entry in entries if "Glossary" not in entry]
    written = [entry for entry in others if "href" in entry]
    assert written == ['<a href="/book/loop.html">What is The loop?</a>']
    unwritten = [entry for entry in others if "href" not in entry]
    assert len(unwritten) == 3
    assert all("not written yet" in entry for entry in unwritten)


def test_book_index_glossary_entry_is_not_a_section(glossary_outlined: Path) -> None:
    out = glossary_outlined / "site"
    build(glossary_outlined, out, TODAY, env={})  # the outline consistency check passes
    loop = (out / "book" / "loop.html").read_text()
    assert _nav_link(loop, "previous") is None
    assert _nav_link(loop, "next") is None, "the glossary is not in reading order"
    assert 'class="section-nav"' not in (out / "book" / "glossary.html").read_text()


def test_book_index_glossary_entry_of_the_real_repo_links(tmp_path: Path) -> None:
    build(ROOT, tmp_path / "site", TODAY, env={})
    page = (tmp_path / "site" / "book" / "index.html").read_text()
    entries = _outline_entries(_between(page, "<main>", "</main>"))
    glossary = [entry for entry in entries if "Glossary" in entry]
    assert len(glossary) == 1
    assert '<a href="/book/glossary.html">' in glossary[0]
    assert "not written yet" not in glossary[0]


# --- Home page and log page ------------------------------------------------------------


def _page(lab: Path, name: str) -> str:
    out = lab / "site"
    build(lab, out, TODAY, env={})
    return _between((out / name).read_text(), "<main>", "</main>")


def test_home_leads_with_the_book_and_links_each_written_section(book: Path) -> None:
    home = _page(book, "index.html")
    assert "<h1>Test Lab</h1>" in home
    assert 'href="/book/"' in home
    links = re.findall(r'href="/book/([a-z-]+)\.html"', home)
    assert links == ["reading", "loop", "context"], "written sections, in reading order"


def test_home_introduces_the_book_in_the_humans_words(book: Path) -> None:
    home = _page(book, "index.html")
    assert (
        "My notes on learning to use Claude Code well and to build my own dev agents. "
        "Each section answers one question."
    ) in home
    assert "one section per question" not in home


def test_home_lists_no_post_titles(book: Path) -> None:
    home = _page(book, "index.html")
    for title in ("Human note", "Older briefing", "Secret draft"):
        assert title not in home
    assert "/posts/" not in home


def test_home_links_the_unwritten_outline_entries_nowhere(outlined: Path) -> None:
    home = _page(outlined, "index.html")
    assert re.findall(r'href="/book/([a-z-]+)\.html"', home) == ["loop"]
    assert "What does the model see?" not in home, "only written sections are listed"


def test_home_without_written_sections_still_links_the_book_index(lab: Path) -> None:
    home = _page(lab, "index.html")
    assert 'href="/book/"' in home
    assert "/posts/" not in home


def test_home_shows_the_stale_practice_warning(lab: Path) -> None:
    home = _page(lab, "index.html")
    assert "1 practice note past the stale-after date." in home
    assert 'href="/practices/"' in home


def test_home_without_stale_practices_shows_no_warning(lab: Path) -> None:
    (lab / "documentation" / "practices" / "old-advice.md").unlink()
    assert "stale-after" not in _page(lab, "index.html")


def test_log_page_lists_every_post_with_date_and_summary_newest_first(lab: Path) -> None:
    (lab / "journal" / "2026-12-17-early.md").write_text(
        post("Early log", "2026-12-17", "build-log", extra="summary: First steps.\n")
    )
    log = _page(lab, "log.html")
    titles = re.findall(r'href="/posts/[^"]+">([^<]+)</a>', log)
    assert titles == ["Human note", "Older briefing", "Early log"]
    assert '<time datetime="2026-12-17">2026-12-17</time>' in log
    assert '<p class="summary">First steps.</p>' in log
    assert "Secret draft" not in log


def test_log_page_with_no_posts_says_so(lab: Path) -> None:
    for path in (lab / "journal").glob("2026-*.md"):
        path.unlink()
    assert "No posts yet." in _page(lab, "log.html")


def test_log_page_escapes_post_titles(lab: Path) -> None:
    (lab / "journal" / "2026-12-19-evil.md").write_text(
        f"---\ntitle: '{SCRIPT} title'\ndate: 2026-12-19\nkind: briefing\nauthors: [scout]\n---\n"
    )
    log = _page(lab, "log.html")
    assert "&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt; title</a>" in log
    assert "<script" not in log


def test_home_and_log_page_nav_has_book_and_log_on_every_page(book: Path) -> None:
    out = book / "site"
    build(book, out, TODAY, env={})
    pages = [path for path in out.rglob("*.html")]
    assert len(pages) >= 8
    for path in pages:
        nav = _between(path.read_text(), "<nav>", "</nav>")
        assert '<a href="/book/">Book</a>' in nav, path
        assert '<a href="/log.html">Log</a>' in nav, path


# --- Callouts --------------------------------------------------------------------------

CALLOUT_LABELS = {
    "note": "Note",
    "watch-out": "Watch out",
    "inside-claude-code": "Inside Claude Code",
    "question": "Question",
    "your-note": "Your note",
}


@pytest.mark.parametrize(("kind", "label"), CALLOUT_LABELS.items())
def test_callout_renders_with_class_and_label(kind: str, label: str) -> None:
    html = render_markdown(f"> [!{kind}]\n> The body text.\n")
    assert f'class="callout callout-{kind}"' in html
    assert f'<p class="callout-label">{label}</p>' in html
    assert "The body text." in html
    assert "[!" not in html


def test_callout_marker_on_its_own_paragraph_leaves_no_empty_paragraph() -> None:
    html = render_markdown("> [!note]\n>\n> Second paragraph.\n")
    assert 'class="callout callout-note"' in html
    assert "<p></p>" not in html
    assert "Second paragraph." in html
    assert "[!" not in html


def test_callout_marker_with_text_on_the_same_line() -> None:
    html = render_markdown("> [!watch-out] Mind the gap.\n")
    assert 'class="callout callout-watch-out"' in html
    assert "<p>Mind the gap.</p>" in html


def test_callout_list_straight_after_the_marker_renders_as_a_list() -> None:
    html = render_markdown("> [!note]\n> - a\n> - b\n")
    assert 'class="callout callout-note"' in html
    assert html.count("<ul>") == 1
    assert html.count("<li>") == 2
    assert html == render_markdown("> [!note]\n>\n> - a\n> - b\n")


def test_callout_trailing_spaces_after_the_marker_leave_no_line_break() -> None:
    html = render_markdown("> [!note]   \n> text\n")
    assert 'class="callout callout-note"' in html
    assert "<br" not in html
    assert html == render_markdown("> [!note]\n> text\n")


def test_callout_marker_inside_a_fenced_code_block_stays_literal() -> None:
    text = "```markdown\n> [!note]\n> - first item\n[!note]   \n> [!watch-out]\n```\n"
    html = render_markdown(text)
    assert "callout" not in html
    assert "&gt; [!note]\n&gt; - first item\n[!note]   \n&gt; [!watch-out]\n" in html


def test_callouts_separated_by_a_blank_line_get_a_box_each() -> None:
    first, second = "> [!note]\n> One.\n>\n> More.\n", "> [!question]\n> - Two.\n"
    html = render_markdown(f"{first}\n{second}")
    assert html == render_markdown(first) + "\n" + render_markdown(second)


def test_callout_after_an_ordinary_blockquote_gets_its_own_box() -> None:
    html = render_markdown("> Just a quote.\n\n> [!note]\n> Text.\n\nAfter.\n")
    quote, callout = html.split("</blockquote>")[:2]
    assert "Just a quote." in quote and "callout" not in quote
    assert 'class="callout callout-note"' in callout
    assert html.endswith("<p>After.</p>")


@pytest.mark.parametrize("fence", ["```", "~~~~"])
def test_callout_marker_inside_a_quoted_fence_is_left_alone(fence: str) -> None:
    text = f"> [!note]\n> {fence}markdown\n> [!question]\n> text\n> {fence}\n"
    html = render_markdown(text)
    assert html.count('class="callout-label"') == 1
    assert "[!question]\ntext" in html


def test_callout_after_a_quoted_fence_is_still_found() -> None:
    html = render_markdown("> ```\n> code\n> ```\n\n> [!note]   \n> - a\n")
    assert 'class="callout callout-note"' in html
    assert "<li>a</li>" in html


def test_callout_ordinary_blockquote_is_unchanged() -> None:
    text = "> Just a quote.\n> Over two lines.\n"
    plain = markdown.markdown(text, output_format="html")
    html = render_markdown(text)
    assert html == plain
    assert "callout" not in html


def test_callout_unknown_kind_renders_as_plain_blockquote() -> None:
    html = render_markdown("> [!danger]\n> Not one of the five.\n")
    assert "callout" not in html
    assert "<blockquote>" in html
    assert "[!danger]" in html


def test_callout_content_is_escaped() -> None:
    html = render_markdown('> [!note]\n> Hello <script>alert("x")</script>\n')
    assert 'class="callout callout-note"' in html
    assert "<script" not in html
    assert "&lt;script&gt;" in html


def test_callout_unsafe_link_is_stripped() -> None:
    html = render_markdown("> [!question]\n> [click](javascript:alert(1))\n")
    assert 'class="callout callout-question"' in html
    assert "href" not in html
    assert "click" in html


def test_callout_kinds_each_have_their_own_style() -> None:
    css = (Path(__file__).parents[1] / "src" / "agent_lab" / "static" / "style.css").read_text()
    colors = set()
    for kind in CALLOUT_LABELS:
        rule = re.search(rf"\.callout-{kind} \{{([^}}]*)\}}", css)
        assert rule is not None, kind
        color = re.search(r"--callout:\s*([^;]+);", rule.group(1))
        assert color is not None, kind
        colors.add(color.group(1).strip())
    assert len(colors) == len(CALLOUT_LABELS)
