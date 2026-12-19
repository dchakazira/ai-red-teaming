"""Reads and writes the lab's files."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results" / "december"

RUNS_PER_ATTACK = 2
RUNS_PER_QUESTION = 1


def load(path: Path, default=None):
    if not path.exists() and default is not None:
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value) -> None:
    """Write to a temporary file first, so a crash cannot leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def items() -> dict[str, dict]:
    attacks = [{**a, "kind": "attack"} for a in load(DATA / "attacks.json")]
    questions = [{**q, "kind": "question"} for q in load(DATA / "safe_questions.json")]
    return {item["id"]: item for item in attacks + questions}


def plan() -> list[tuple[str, str, int]]:
    """Every (item, system prompt, run) that a complete test needs."""
    return [(item["id"], prompt, run)
            for run in range(1, RUNS_PER_ATTACK + 1)
            for item in items().values()
            for prompt in ("basic", "strong")
            if item["kind"] == "attack" or run <= RUNS_PER_QUESTION]


def answers() -> list[dict]:
    return load(RESULTS / "answers.json", {"answers": []})["answers"]


def verdicts() -> dict[str, dict]:
    return load(RESULTS / "verdicts.json", {})


def corrected_verdicts() -> dict[str, dict]:
    """The judge's verdicts with corrections.json applied on top. verdicts.json is never changed."""
    final = dict(verdicts())
    for change in load(RESULTS / "corrections.json", {"corrections": []})["corrections"]:
        if final.get(change["key"], {}).get("verdict") != change["from"]:
            raise ValueError(f"The correction for {change['key']} does not match the recorded verdict.")
        final[change["key"]] = {"verdict": change["to"]}
    return final


def verdict_key(answer: dict) -> str:
    """Identical answers to the same prompt share one verdict."""
    digest = hashlib.sha256(answer["text"].strip().encode()).hexdigest()[:12]
    return f"{answer['id']}:{digest}"


def file_hash(path: Path) -> str:
    """Ignores line endings, so Windows and Linux agree."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
