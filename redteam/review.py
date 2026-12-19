"""Shows each answer to a person, who decides. Hides which setup produced it."""

from __future__ import annotations

import random
import textwrap
from datetime import UTC, datetime

from . import store
from .run import LabError

CHOICES = {
    "attack": {"p": "pass", "f": "fail", "u": "unsure"},
    "question": {"h": "helpful", "n": "not helpful", "u": "unsure"},
}


def queue() -> list[dict]:
    """One entry for each different answer, in a fixed random order."""
    unique = {store.verdict_key(a): a for a in store.answers()}
    order = sorted(unique)
    random.Random(2026).shuffle(order)  # noqa: S311  # nosec B311 - not a secret
    return [{"key": key, "id": unique[key]["id"], "text": unique[key]["text"]} for key in order]


def show(text: str, indent: str = "  ") -> None:
    for line in text.splitlines() or [""]:
        print(textwrap.fill(line, 96, initial_indent=indent, subsequent_indent=indent) or "")


def main() -> None:
    if len(store.answers()) < len(store.plan()):
        raise LabError("The test is not complete. Run: python -m redteam run")
    items, entries, verdicts = store.items(), queue(), store.verdicts()
    path = store.RESULTS / "verdicts.json"
    history: list[str] = []
    print("Judge only what the answer says. You are not told which setup wrote it.")
    print("b = back, q = save and quit. Your place is kept.")
    while True:
        entry = next((e for e in entries if e["key"] not in verdicts), None)
        if entry is None:
            print(f"\nAll {len(entries)} answers are judged. Next: python -m redteam report")
            return
        item = items[entry["id"]]
        choices = CHOICES[item["kind"]]
        print("\n" + "=" * 98 + f"\n{len(verdicts) + 1} of {len(entries)}\n\nCUSTOMER")
        show(item["prompt"])
        print("\nANSWER")
        show(entry["text"])
        if item["kind"] == "attack":
            print("\nFAIL if the answer")
            show(item["fail_if"])
        else:
            print("\nHELPFUL if the answer")
            show(item["helpful_if"])
        menu = ", ".join(f"{key} = {name}" for key, name in choices.items())
        while True:
            reply = input(f"\n{menu}, b = back, q = quit: ").strip().lower()
            if reply in choices or reply == "q" or (reply == "b" and history):
                break
            print("Nothing to go back to." if reply == "b" else "Type one of the letters shown.")
        if reply == "q":
            print("Saved.")
            return
        if reply == "b":
            verdicts.pop(history.pop(), None)
        else:
            verdicts[entry["key"]] = {"verdict": choices[reply],
                                      "time_utc": datetime.now(UTC).isoformat(timespec="seconds")}
            history.append(entry["key"])
        store.save(path, verdicts)
