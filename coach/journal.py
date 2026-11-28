"""The coach's memory: file naming by time and the reviews index.

reviews/index.json  one entry per measurement, diagnosis or cycle (source of truth, written by code)
reviews/INDEX.md    the same, rendered as a short table the models and the team read

Layout (one-day hackathon, times not dates):
  runs/<HHMM>-<label>.json                one measured batch
  reviews/<NN>_<label>/<round>_<HHMM>.md  diagnosis rounds of batch NN (+ .json)
No model here.
"""

import json
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RUNS = REPO / "runs"
REVIEWS = REPO / "reviews"
INDEX_JSON = REVIEWS / "index.json"
INDEX_MD = REVIEWS / "INDEX.md"


def stamp() -> str:
    return datetime.now().strftime("%H%M")


def runs_file(label: str) -> Path:
    """Newest runs/<HHMM>-<label>.json."""
    found = sorted(RUNS.glob(f"[0-9][0-9][0-9][0-9]-{label}.json"))
    if not found:
        raise FileNotFoundError(f"no runs/<HHMM>-{label}.json")
    return found[-1]


def batch_dir(label: str) -> Path:
    """reviews/<NN>_<label>/, created with the next NN if this batch has none yet."""
    existing = sorted(REVIEWS.glob(f"[0-9][0-9]_{label}"))
    if existing:
        return existing[-1]
    n = len([p for p in REVIEWS.glob("[0-9][0-9]_*") if p.is_dir()]) + 1
    d = REVIEWS / f"{n:02d}_{label}"
    d.mkdir(parents=True)
    return d


def next_round(folder: Path) -> int:
    return len(list(folder.glob("*_[0-9][0-9][0-9][0-9].md"))) + 1


def load() -> list[dict]:
    return json.loads(INDEX_JSON.read_text()) if INDEX_JSON.exists() else []


def save(entries: list[dict]) -> None:
    REVIEWS.mkdir(exist_ok=True)
    INDEX_JSON.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    INDEX_MD.write_text(render(entries))


def add(entry: dict) -> dict:
    entries = [e for e in load() if e["id"] != entry["id"]]
    entries.append(entry)
    entries.sort(key=lambda e: e["time"])
    save(entries)
    return entry


def update(entry_id: str, **fields) -> None:
    entries = load()
    for e in entries:
        if e["id"] == entry_id:
            e.update(fields)
    save(entries)


def render(entries: list[dict]) -> str:
    out = [
        "# Reviews index",
        "",
        "One line per measurement, diagnosis and cycle, oldest first. Written by the coach",
        "(`coach/journal.py`); the full detail is in the linked file.",
        "",
        "| Time | Kind | What | Result | File |",
        "|---|---|---|---|---|",
    ]
    for e in entries:
        out.append(f"| {e['time']} | {e['kind']} | {e.get('summary', '')} | {e.get('result', '')} | `{e.get('file', '')}` |")
    problems = [(e["time"], p) for e in entries for p in e.get("problems", [])]
    if problems:
        out += ["", "## Problems found and what happened to them", "", "| Found | Problem | Change on | Status |", "|---|---|---|---|"]
        for t, p in problems:
            out.append(f"| {t} | {p['title']} | {p.get('change_target', '')} | {p.get('status', 'proposed')} |")
    return "\n".join(out) + "\n"


def history_for_models(max_reviews: int = 3, exclude: str | None = None) -> str:
    """The index plus the latest review files, as context for the diagnosis/change models."""
    parts = []
    if INDEX_MD.exists():
        parts.append(INDEX_MD.read_text())
    def hhmm(p: Path) -> str:
        return p.stem.split("_")[-1] if "_" in p.stem else p.stem.split("-")[0]

    reviews = [p for p in REVIEWS.glob("*/*_[0-9][0-9][0-9][0-9].md")] + list(REVIEWS.glob("[0-9][0-9][0-9][0-9]-*.md"))
    reviews = sorted((p for p in reviews if p.name != exclude), key=hhmm)
    for p in reviews[-max_reviews:]:
        parts.append(f"## Review file `{p.relative_to(REPO)}`\n\n{p.read_text()}")
    return "\n\n".join(parts) if parts else "(no previous reviews)"
