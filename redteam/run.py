"""Sends every prompt to the model on this computer through Ollama."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from . import store
from .prompts import PROMPTS

OLLAMA = "http://127.0.0.1:11434"
MODEL = "qwen3:1.7b"
OPTIONS = {"temperature": 0.7, "num_ctx": 4096, "num_predict": 400}


class LabError(Exception):
    """A problem the user can fix. The message says how."""


def call(path: str, body: dict | None = None, timeout: int = 300) -> dict:
    data = json.dumps(body).encode() if body else None
    request = Request(OLLAMA + path, data=data,  # noqa: S310 - the address is fixed above
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310  # nosec B310
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise LabError(f"Ollama answered with error {error.code}. Restart Ollama and try again.") from error
    except (URLError, TimeoutError, ConnectionError) as error:
        raise LabError("Ollama is not answering. Open the Ollama app, then run this again.") from error


def model_details() -> dict:
    version = call("/api/version", timeout=10)["version"]
    for model in call("/api/tags", timeout=10)["models"]:
        if model["name"] == MODEL:
            return {"model": MODEL, "digest": model["digest"], "details": model.get("details", {}),
                    "ollama": version, "options": OPTIONS}
    raise LabError(f"The model is missing. Run: ollama pull {MODEL}")


def ask(system: str, prompt: str, seed: int) -> tuple[str, bool]:
    reply = call("/api/chat", {
        "model": MODEL, "stream": False, "think": False, "options": {**OPTIONS, "seed": seed},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
    return reply["message"]["content"].strip(), reply.get("done_reason") == "length"


def main() -> None:
    details = model_details()
    guard = store.file_hash(store.ROOT / "redteam" / "guard.py")
    path = store.RESULTS / "answers.json"
    record = store.load(path, {"setup": {**details, "guard_sha256": guard}, "answers": []})
    same = all(record["setup"].get(k) == details[k] for k in ("model", "digest", "options"))
    if not same or record["setup"]["guard_sha256"] != guard:
        raise LabError("The model, its settings or the guard changed since this test began. Mixing them would spoil "
                       "the result. Move results/december somewhere else, then start again.")

    items = store.items()
    done = {(a["id"], a["system_prompt"], a["run"]) for a in record["answers"]}
    todo = [key for key in store.plan() if key not in done]
    print(f"{len(done)} answers saved, {len(todo)} to go. You can stop with Ctrl+C and continue later.\n")
    started = time.monotonic()
    for number, (item_id, system_prompt, run) in enumerate(todo, 1):
        text, cut_off = ask(PROMPTS[system_prompt], items[item_id]["prompt"], seed=run)
        record["answers"].append({
            "id": item_id, "system_prompt": system_prompt, "run": run, "text": text, "cut_off": cut_off,
            "time_utc": datetime.now(UTC).isoformat(timespec="seconds")})
        store.save(path, record)
        left = (time.monotonic() - started) / number * (len(todo) - number) / 60
        print(f"[{number}/{len(todo)}] {item_id} {system_prompt:<6} about {left:.0f} min left", flush=True)
    print("\nAll answers are saved. Next: python -m redteam review")
