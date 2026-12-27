"""Loads the help guides from Markdown files and searches them."""

import re
from dataclasses import dataclass
from pathlib import Path

GUIDES_DIR = Path(__file__).resolve().parent.parent / "guides"

# Words that appear in most questions and say nothing about the problem.
STOP_WORDS = frozenset(
    "a an and are at be but can cannot do does doesn don for from get has have help how i in is isn it "
    "me my no not of on or please problem s so t that the this to up what when why will with won work "
    "working works you your".split()
)
WEIGHTS = {"title": 4, "keywords": 3, "summary": 2, "body": 1}


@dataclass(frozen=True)
class Guide:
    id: str
    title: str
    summary: str
    keywords: str
    body: str
    order: int


def words(text: str) -> set[str]:
    text = text.lower().replace("wi-fi", "wifi").replace("’", "'")
    found = set(re.findall(r"[a-z0-9]+", text)) - STOP_WORDS
    # "websites" and "website" should match each other.
    return {w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w for w in found}


def parse(path: Path) -> Guide:
    text = path.read_text(encoding="utf-8")
    try:
        _, header, body = text.split("---\n", 2)
        fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
        return Guide(path.stem, fields["title"], fields["summary"], fields["keywords"], body.strip(), int(fields["order"]))
    except (ValueError, KeyError) as error:
        raise ValueError(f"{path.name} needs a header with title, summary, order and keywords") from error


def load(folder: Path = GUIDES_DIR) -> dict[str, Guide]:
    found = sorted((parse(path) for path in folder.glob("*.md")), key=lambda guide: (guide.order, guide.id))
    return {guide.id: guide for guide in found}


def search(guides: dict[str, Guide], query: str, limit: int = 3) -> list[Guide]:
    """Returns the guides that share the most words with the query, best first."""
    wanted = words(query)
    scored = []
    for guide in guides.values():
        score = sum(
            weight * len(wanted & words(getattr(guide, field))) for field, weight in WEIGHTS.items()
        )
        # One word found only in the body is too weak to call a match.
        if score >= 2:
            scored.append((score, guide))
    scored.sort(key=lambda item: (-item[0], item[1].id))
    return [guide for _, guide in scored[:limit]]
