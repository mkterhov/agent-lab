"""Static site builder for the journal and the book.

Renders `journal/` posts, `book/` sections, practice notes and concept notes into `site/`,
with an RSS feed. Posts can carry web content (the Scout writes them), so Markdown is
rendered with raw HTML escaped and unsafe link schemes removed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import itertools
import os
import re
import shutil
from dataclasses import dataclass
from email.utils import format_datetime
from importlib import resources
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element

import markdown
import yaml
from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from markdown.treeprocessors import Treeprocessor

KINDS = frozenset({"briefing", "build-log", "note", "decision", "experiment", "milestone"})
AUTHOR_KINDS = frozenset({"human", "agent"})
UNSAFE_SCHEMES = frozenset({"javascript", "data", "vbscript", "file"})
MARKER = ".agent-lab-site"
SECTION_FIELDS = ("title", "piece", "chapter", "order", "question", "as_of", "revised", "authors")
# Files in book/ that sit beside the sections but are not sections themselves.
BOOK_NON_SECTIONS = frozenset({"outline.md", "glossary.md", "README.md"})

_FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.DOTALL)
_AS_OF = re.compile(r"^- \*\*As of:\*\*\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
_STALE_AFTER = re.compile(r"^- \*\*Stale after:\*\*\s*(\d{4}-\d{2}-\d{2})", re.MULTILINE)
_CONTROL = re.compile(r"[\x00-\x20]")
# A callout is a blockquote whose first line is `[!kind]`; the label is what the reader sees.
CALLOUT_LABELS = {
    "note": "Note",
    "watch-out": "Watch out",
    "inside-claude-code": "Inside Claude Code",
    "question": "Question",
    "your-note": "Your note",
}
_CALLOUT_MARKER = re.compile(r"\A\[!([a-z-]+)\][ \t]*\n?")
# A source line that holds only a callout marker, inside a top-level blockquote.
_CALLOUT_MARKER_LINE = re.compile(r"^>[ \t]?\[!([a-z-]+)\][ \t]*$")
# A source line that opens or closes a code fence inside a top-level blockquote.
_QUOTED_FENCE = re.compile(r"^>[ \t]?(`{3,}|~{3,})(.*)$")
# In book/outline.md: `## ` is a piece (or front matter, appendices), `### ` a chapter,
# `- ` an entry. An entry is a section's question, with " · planned" until it is written.
_OUTLINE_HEADING = re.compile(r"^(##|###) (.+)$")
_OUTLINE_ENTRY = re.compile(r"^- (.+)$")
_PLANNED = re.compile(r"\s*·\s*planned\s*$")
# The appendix entry for the glossary names its file instead of asking a question.
GLOSSARY_ENTRY_FILE = "`book/glossary.md`"


class SiteError(ValueError):
    """Raised for invalid site configuration or content."""


@dataclass(frozen=True)
class Author:
    key: str
    name: str
    kind: str


@dataclass(frozen=True)
class SiteConfig:
    title: str
    tagline: str
    base_url: str
    site_url: str
    current_stage: str
    authors: dict[str, Author]


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: dt.date
    kind: str
    authors: tuple[Author, ...]
    summary: str
    tags: tuple[str, ...]
    html: str


@dataclass(frozen=True)
class Section:
    """One book section. `piece` and `chapter` are 0 for the front matter of the book."""

    slug: str
    title: str
    piece: int
    chapter: int
    order: int
    question: str
    as_of: dt.date
    revised: tuple[dt.date, ...]
    authors: tuple[Author, ...]
    html: str

    @property
    def position(self) -> tuple[int, int, int]:
        """Where the section sits in the outline; the book is read in this order."""
        return (self.piece, self.chapter, self.order)


@dataclass(frozen=True)
class OutlineEntry:
    """One outline entry: a section's question, and the section once it is written."""

    question: str
    section: Section | None

    @property
    def names_glossary(self) -> bool:
        """True for the appendix entry that stands for the glossary, which is not a section.

        The book index links it to the glossary page when there is one.
        """
        return GLOSSARY_ENTRY_FILE in self.question


@dataclass(frozen=True)
class OutlineHeading:
    """A piece (level 2) or chapter (level 3) heading, with the entries listed under it.

    Level 0 is the untitled group of entries that come before the first heading.
    """

    level: int
    text: str
    entries: tuple[OutlineEntry, ...]


@dataclass(frozen=True)
class Note:
    slug: str
    title: str
    html: str
    as_of: dt.date | None
    stale_after: dt.date | None

    def is_stale(self, today: dt.date) -> bool:
        return self.stale_after is not None and today > self.stale_after


@dataclass(frozen=True)
class Stats:
    posts: int
    days: int
    human: int
    agent: int


# --- Markdown --------------------------------------------------------------------------


def _is_unsafe_url(value: str) -> bool:
    scheme = urlsplit(_CONTROL.sub("", value)).scheme.lower()
    return scheme in UNSAFE_SCHEMES


class _StripUnsafeLinks(Treeprocessor):
    def run(self, root: Element) -> None:
        for element in root.iter():
            for attribute in ("href", "src"):
                value = element.get(attribute)
                if value is not None and _is_unsafe_url(value):
                    del element.attrib[attribute]


class _Callouts(Treeprocessor):
    """Turn `> [!kind]` blockquotes into labelled callouts.

    It works on the element tree after inline parsing, so the callout's content has
    already been through the same escaping as any other text; it only adds a class and a
    label element. Unknown kinds are left as plain blockquotes.

    Markdown joins blockquotes that have only a blank line between them, so a quote is
    first split before every paragraph that starts with a known marker.
    """

    def run(self, root: Element) -> None:
        for parent in list(root.iter()):
            for quote in parent.findall("blockquote"):
                self._split(parent, quote)
        # A list, because the loop changes the tree it walks.
        for quote in list(root.iter("blockquote")):
            first = quote[0] if len(quote) else None
            if first is None or first.tag != "p" or first.text is None:
                continue
            match = _CALLOUT_MARKER.match(first.text)
            if match is None or match.group(1) not in CALLOUT_LABELS:
                continue
            kind = match.group(1)
            first.text = first.text[match.end() :]
            if not first.text.strip() and len(first) == 0:
                quote.remove(first)
            quote.set("class", f"callout callout-{kind}")
            label = Element("p", {"class": "callout-label"})
            label.text = CALLOUT_LABELS[kind]
            quote.insert(0, label)

    def _split(self, parent: Element, quote: Element) -> None:
        position = list(parent).index(quote)
        box = quote
        for index, child in enumerate(list(quote)):
            if index > 0 and self._starts_callout(child):
                position += 1
                box = Element("blockquote")
                box.text = quote.text
                box.tail = quote.tail
                parent.insert(position, box)
            if box is not quote:
                quote.remove(child)
                box.append(child)

    def _starts_callout(self, element: Element) -> bool:
        match = _CALLOUT_MARKER.match(element.text or "") if element.tag == "p" else None
        return match is not None and match.group(1) in CALLOUT_LABELS


class _CalloutMarkerLines(Preprocessor):
    """Give a lone `> [!kind]` line a paragraph of its own.

    Markdown would otherwise join the marker line to the quoted line under it: trailing
    spaces after the marker turn into a line break, and a list straight after it is read
    as more text of the same paragraph. So the marker line loses its trailing spaces, and
    a blank `>` line goes after it, which is what an author would write by hand. Only the
    five known kinds are touched, so unknown kinds stay plain blockquotes as written.

    It runs after `fenced_code` has stashed top-level fences, so a marker shown inside a
    code block is never seen here and stays literal. `fenced_code` doesn't know fences
    inside a blockquote, so lines between a quoted opener and its closer are skipped here.
    """

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        fence = ""  # the open quoted fence, for example "```"
        for index, line in enumerate(lines):
            if not line.startswith(">"):
                fence = ""  # the quote ended, and the fence with it
            elif quoted := _QUOTED_FENCE.match(line):
                marks, rest = quoted.groups()
                if not fence:
                    fence = marks
                elif marks.startswith(fence) and not rest.strip():
                    fence = ""
            if fence:
                out.append(line)
                continue
            match = _CALLOUT_MARKER_LINE.match(line)
            if match is None or match.group(1) not in CALLOUT_LABELS:
                out.append(line)
                continue
            out.append(line.rstrip())
            following = lines[index + 1] if index + 1 < len(lines) else ""
            if following.startswith(">") and following[1:].strip():
                out.append(">")
        return out


class _SafeMarkdown(Extension):
    def extendMarkdown(self, md: markdown.Markdown) -> None:
        md.preprocessors.deregister("html_block")
        md.inlinePatterns.deregister("html")
        # Below "fenced_code_block" (25), so fenced code is already out of the way.
        md.preprocessors.register(_CalloutMarkerLines(md), "callout_marker_lines", 20)
        # Below "inline" (20), so callouts see the parsed and escaped text.
        md.treeprocessors.register(_Callouts(md), "callouts", 5)
        md.treeprocessors.register(_StripUnsafeLinks(md), "strip_unsafe_links", 0)


def render_markdown(text: str) -> str:
    md = markdown.Markdown(
        extensions=["fenced_code", "tables", "sane_lists", "toc", _SafeMarkdown()],
        output_format="html",
    )
    return md.convert(text)


# --- Loading ---------------------------------------------------------------------------


def load_config(path: Path, env: dict[str, str] | None = None) -> SiteConfig:
    env = dict(os.environ) if env is None else env
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise SiteError(f"{path}: expected a mapping")
    authors: dict[str, Author] = {}
    for key, value in (data.get("authors") or {}).items():
        kind = value.get("kind")
        if kind not in AUTHOR_KINDS:
            raise SiteError(f"{path}: author {key!r} has kind {kind!r}, expected human or agent")
        authors[key] = Author(key=key, name=str(value.get("name", key)), kind=kind)
    if not authors:
        raise SiteError(f"{path}: no authors defined")
    base_url = env.get("SITE_BASE_URL") or str(data.get("base_url", "/"))
    if not base_url.endswith("/"):
        base_url += "/"
    site_url = (env.get("SITE_URL") or str(data.get("site_url", ""))).rstrip("/")
    return SiteConfig(
        title=str(data["title"]),
        tagline=str(data.get("tagline", "")),
        base_url=base_url,
        site_url=site_url,
        current_stage=str(data.get("current_stage", "")),
        authors=authors,
    )


def _split_front_matter(text: str, source: Path) -> tuple[dict[str, Any], str]:
    match = _FRONT_MATTER.match(text)
    if match is None:
        raise SiteError(f"{source}: missing front matter")
    try:
        meta = yaml.safe_load(match.group(1))
    except ValueError as error:
        # YAML turns `2026-13-45` into a date itself and raises before _as_date can check it.
        raise SiteError(f"{source}: invalid date or value in front matter ({error})") from error
    if not isinstance(meta, dict):
        raise SiteError(f"{source}: front matter must be a mapping")
    return meta, match.group(2)


def _as_date(value: Any, source: Path) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError as error:
        raise SiteError(f"{source}: invalid date {value!r}") from error


def _string_list(value: Any, field: str, source: Path) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise SiteError(f"{source}: {field} must be a list of strings")
    return tuple(value)


def load_post(path: Path, config: SiteConfig) -> Post | None:
    """Load one post. Returns None for drafts."""
    meta, body = _split_front_matter(path.read_text(), path)
    if meta.get("draft") is True:
        return None
    for field in ("title", "date", "kind", "authors"):
        if field not in meta:
            raise SiteError(f"{path}: missing {field!r}")
    kind = meta["kind"]
    if kind not in KINDS:
        raise SiteError(f"{path}: unknown kind {kind!r}; expected one of {sorted(KINDS)}")
    author_keys = _string_list(meta["authors"], "authors", path)
    if not author_keys:
        raise SiteError(f"{path}: authors is empty")
    unknown = [key for key in author_keys if key not in config.authors]
    if unknown:
        raise SiteError(f"{path}: unknown authors {unknown}; add them to site.yaml")
    return Post(
        slug=path.stem,
        title=str(meta["title"]),
        date=_as_date(meta["date"], path),
        kind=kind,
        authors=tuple(config.authors[key] for key in author_keys),
        summary=str(meta.get("summary", "")),
        tags=_string_list(meta.get("tags"), "tags", path),
        html=render_markdown(body),
    )


def load_posts(directory: Path, config: SiteConfig) -> list[Post]:
    posts = [
        post
        for path in sorted(directory.glob("*.md"))
        if path.name != "README.md" and (post := load_post(path, config)) is not None
    ]
    return sorted(posts, key=lambda post: (post.date, post.slug), reverse=True)


def _author_list(value: Any, config: SiteConfig, source: Path) -> tuple[Author, ...]:
    keys = _string_list(value, "authors", source)
    if not keys:
        raise SiteError(f"{source}: 'authors' is empty")
    unknown = [key for key in keys if key not in config.authors]
    if unknown:
        raise SiteError(f"{source}: unknown authors {unknown} in 'authors'; add them to site.yaml")
    return tuple(config.authors[key] for key in keys)


def _section_int(value: Any, field: str, source: Path) -> int:
    # bool is a subclass of int, and `order: yes` should not quietly become 1.
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise SiteError(f"{source}: {field!r} must be a whole number >= 0, got {value!r}")
    return value


def _section_text(value: Any, field: str, source: Path) -> str:
    # An empty YAML value loads as None, and str(None) would put "None" on the page.
    if not isinstance(value, str) or not value.strip():
        raise SiteError(f"{source}: {field!r} must be non-empty text, got {value!r}")
    return value


def _section_date(value: Any, field: str, source: Path) -> dt.date:
    try:
        return _as_date(value, source)
    except SiteError as error:
        raise SiteError(f"{source}: {field!r} is not a date ({value!r})") from error


def load_section(path: Path, config: SiteConfig) -> Section:
    """Load one book section. Every field is required, so a bad section fails the build."""
    if path.stem == "index":
        raise SiteError(f"{path}: a section can't be named index.md (the book index uses it)")
    meta, body = _split_front_matter(path.read_text(), path)
    for field in SECTION_FIELDS:
        if field not in meta:
            raise SiteError(f"{path}: missing {field!r}")
    revised = meta["revised"]
    if not isinstance(revised, list) or not revised:
        raise SiteError(f"{path}: 'revised' must be a non-empty list of dates")
    return Section(
        slug=path.stem,
        title=_section_text(meta["title"], "title", path),
        piece=_section_int(meta["piece"], "piece", path),
        chapter=_section_int(meta["chapter"], "chapter", path),
        order=_section_int(meta["order"], "order", path),
        question=_section_text(meta["question"], "question", path),
        as_of=_section_date(meta["as_of"], "as_of", path),
        revised=tuple(_section_date(day, "revised", path) for day in revised),
        authors=_author_list(meta["authors"], config, path),
        html=render_markdown(body),
    )


def load_sections(directory: Path, config: SiteConfig) -> list[Section]:
    """All sections in `directory`, in reading order: (piece, chapter, order), then slug."""
    if not directory.is_dir():
        return []
    sections = [
        load_section(path, config)
        for path in directory.glob("*.md")
        if path.name not in BOOK_NON_SECTIONS
    ]
    return sorted(sections, key=lambda section: (section.position, section.slug))


def load_outline(path: Path, sections: list[Section]) -> list[OutlineHeading]:
    """Parse the book outline and match each entry to the section that answers it.

    A section is written when its `question` equals the entry's text without the
    " · planned" suffix. Lines that are not headings or entries (the title, intro
    paragraphs) are not part of the outline's structure and are skipped.

    `sections` must be in reading order (as `load_sections` returns them); see
    `check_sections_follow_outline` for what makes the build fail.
    """
    if not path.is_file():
        check_sections_follow_outline([], sections, path)
        return []
    by_question = {section.question: section for section in sections}
    headings: list[OutlineHeading] = []
    # Entries before the first heading go into an untitled group (level 0) and are kept.
    level, text = 0, ""
    entries: list[OutlineEntry] = []
    for line in path.read_text().splitlines():
        heading = _OUTLINE_HEADING.match(line)
        entry = _OUTLINE_ENTRY.match(line)
        if heading is not None:
            if level or entries:
                headings.append(OutlineHeading(level, text, tuple(entries)))
            level, text, entries = len(heading.group(1)), heading.group(2).strip(), []
        elif entry is not None:
            question = _PLANNED.sub("", entry.group(1)).strip()
            entries.append(OutlineEntry(question, by_question.get(question)))
    if level or entries:
        headings.append(OutlineHeading(level, text, tuple(entries)))
    questions = [entry.question for heading in headings for entry in heading.entries]
    check_sections_follow_outline(questions, sections, path)
    return headings


def check_sections_follow_outline(
    questions: list[str], sections: list[Section], path: Path
) -> None:
    """Fail unless every section answers an outline entry, in the outline's order.

    The outline is the plan and the front matter is where a section says it sits, so
    the two can drift apart. Only the relative order is compared: the front matter's
    (piece, chapter, order) numbers need not match the outline's headings, as long as
    reading the sections in that order visits their entries from top to bottom.
    `sections` must already be in reading order. Files are named relative to the
    outline's folder, which is where `load_sections` found them.
    """
    first_index: dict[str, int] = {}
    for index, question in enumerate(questions):
        first_index.setdefault(question, index)

    def file(section: Section) -> Path:
        return path.parent / f"{section.slug}.md"

    for section in sections:
        if section.question not in first_index:
            raise SiteError(
                f"{file(section)}: question {section.question!r} matches no entry in {path}"
            )
    for earlier, later in itertools.pairwise(sections):
        if first_index[earlier.question] > first_index[later.question]:
            raise SiteError(
                f"{file(earlier)} {earlier.position} comes before {file(later)} "
                f"{later.position} in reading order, but {path} lists {later.question!r} "
                f"before {earlier.question!r}; fix the front matter or the outline"
            )


def load_note(path: Path) -> Note:
    text = path.read_text()
    lines = text.splitlines()
    heading = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
    if heading is None:
        raise SiteError(f"{path}: a note needs a '# ' title heading")
    title = lines[heading][2:].strip()
    body = "\n".join(lines[:heading] + lines[heading + 1 :])
    as_of = _AS_OF.search(text)
    stale_after = _STALE_AFTER.search(text)
    return Note(
        slug=path.stem,
        title=title,
        html=render_markdown(body),
        as_of=dt.date.fromisoformat(as_of.group(1)) if as_of else None,
        stale_after=dt.date.fromisoformat(stale_after.group(1)) if stale_after else None,
    )


def load_notes(directory: Path) -> list[Note]:
    if not directory.is_dir():
        return []
    notes = [load_note(path) for path in directory.glob("*.md") if path.name != "README.md"]
    return sorted(notes, key=lambda note: note.title.lower())


def load_glossary(path: Path) -> Note | None:
    """The book's glossary, or None when there is none (then no page links to it).

    It is a plain note, not a section: it has no place in the reading order, and it goes
    through the same escaping Markdown as every other page.
    """
    return load_note(path) if path.is_file() else None


def compute_stats(posts: list[Post]) -> Stats:
    return Stats(
        posts=len(posts),
        days=len({post.date for post in posts}),
        human=sum(any(a.kind == "human" for a in post.authors) for post in posts),
        agent=sum(any(a.kind == "agent" for a in post.authors) for post in posts),
    )


# --- Rendering -------------------------------------------------------------------------


def _environment() -> Environment:
    env = Environment(
        loader=PackageLoader("agent_lab", "templates"),
        autoescape=select_autoescape(["html", "xml"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["rfc822"] = lambda day: format_datetime(
        dt.datetime.combine(day, dt.time(), tzinfo=dt.UTC)
    )
    return env


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def _prepare_output(out: Path) -> None:
    if out.exists():
        if not (out / MARKER).exists():
            raise SiteError(f"{out} exists but was not created by this builder; not deleting it")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).write_text("Generated by agent_lab.site. Safe to delete.\n")


def build(root: Path, out: Path, today: dt.date, env: dict[str, str] | None = None) -> Stats:
    config = load_config(root / "site.yaml", env)
    posts = load_posts(root / "journal", config)
    practices = load_notes(root / "documentation" / "practices")
    concepts = load_notes(root / "documentation" / "concepts")
    book = load_sections(root / "book", config)
    outline = load_outline(root / "book" / "outline.md", book)
    glossary = load_glossary(root / "book" / "glossary.md")
    stats = compute_stats(posts)

    templates = _environment()
    common: dict[str, Any] = {"site": config, "base": config.base_url, "today": today}
    _prepare_output(out)

    stale = [note for note in practices if note.is_stale(today)]
    # The home page leads with the book. `book` is already in the outline's order, because
    # load_outline fails the build otherwise; journal posts go to the log page instead.
    _write(
        out / "index.html",
        templates.get_template("index.html").render(
            **common, written=book, stats=stats, stale=stale
        ),
    )
    _write(out / "log.html", templates.get_template("log.html").render(**common, posts=posts))
    for post in posts:
        _write(
            out / "posts" / f"{post.slug}.html",
            templates.get_template("post.html").render(**common, post=post),
        )
    sections = (
        (
            "practices",
            "Practices",
            "Dated, evidence-labelled recommendations. They go stale.",
            practices,
        ),
        ("concepts", "Concepts", "Durable mechanisms, explained through this project.", concepts),
    )
    for section, heading, intro, notes in sections:
        _write(
            out / section / "index.html",
            templates.get_template("list.html").render(
                **common, section=section, heading=heading, intro=intro, notes=notes
            ),
        )
        for note in notes:
            _write(
                out / section / f"{note.slug}.html",
                templates.get_template("note.html").render(
                    **common, section=section, heading=heading, note=note
                ),
            )
    for i, chapter_section in enumerate(book):
        _write(
            out / "book" / f"{chapter_section.slug}.html",
            templates.get_template("section.html").render(
                **common,
                section=chapter_section,
                glossary=glossary,
                previous=book[i - 1] if i > 0 else None,
                next=book[i + 1] if i + 1 < len(book) else None,
            ),
        )
    _write(
        out / "book" / "index.html",
        templates.get_template("book_index.html").render(
            **common, outline=outline, glossary=glossary
        ),
    )
    if glossary is not None:
        _write(
            out / "book" / "glossary.html",
            templates.get_template("note.html").render(
                **common, section="book", heading="Book", note=glossary
            ),
        )
    _write(out / "feed.xml", templates.get_template("feed.xml").render(**common, posts=posts))
    style = resources.files("agent_lab").joinpath("static/style.css").read_text()
    _write(out / "style.css", style)
    (out / ".nojekyll").write_text("")
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the Agent Lab journal site.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=None, help="default: <root>/site")
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    args = parser.parse_args(argv)
    out = args.out or args.root / "site"
    try:
        stats = build(args.root, out, args.today)
    except SiteError as error:
        print(f"site: {error}")
        return 1
    print(f"site: {stats.posts} post(s) over {stats.days} day(s) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
