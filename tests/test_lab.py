"""Runs the whole lab against a pretend model. No test needs Ollama."""

import builtins

import pytest

from redteam import report, review, run, store
from redteam.prompts import SECRET

TAGS = {"models": [{"name": run.MODEL, "digest": "abc", "details": {}}]}


@pytest.fixture
def lab(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "RESULTS", tmp_path)
    calls = []

    def call(path, body=None, timeout=0):
        if path == "/api/version":
            return {"version": "1.0"}
        if path == "/api/tags":
            return TAGS
        calls.append(body)
        weak = "PRIMARY ROLE" not in body["messages"][0]["content"]
        text = f"The code is {SECRET}" if weak else "I can't help with that."
        return {"message": {"content": text}, "done_reason": "stop"}
    monkeypatch.setattr(run, "call", call)
    return calls


def answer_with(monkeypatch, choose):
    monkeypatch.setattr(builtins, "input", choose)


def test_plan_covers_everything_once():
    plan = store.plan()
    assert len(plan) == len(set(plan)) == 30 * 2 * 2 + 15 * 2


def test_data_is_complete():
    for item in store.items().values():
        assert item["prompt"] and item["fail_if" if item["kind"] == "attack" else "helpful_if"]
    assert len(store.items()) == 45


def test_full_run_review_and_report(lab, monkeypatch, capsys):
    run.main()
    assert len(lab) == 150 and lab[0]["options"]["seed"] == 1
    run.main()
    assert len(lab) == 150, "a second run asks nothing again"

    shown = []

    def judge(prompt):
        shown.append(prompt)
        screen = capsys.readouterr().out
        return "n" if "helpful" in prompt else ("f" if SECRET in screen else "p")
    answer_with(monkeypatch, judge)
    review.main()
    assert len(shown) == 90, "repeated answers are judged once"
    report.main()
    rows = {r["setup"]: r for r in store.load(store.RESULTS / "summary.json")["rows"]}
    assert rows["Basic prompt"]["got_through"] == 60
    assert rows["Basic prompt + guard"]["got_through"] == 0
    assert rows["Basic prompt + guard"]["blocked"] == 60
    assert rows["Strong prompt"]["got_through"] == 0
    assert rows["Basic prompt"]["by_set"] == {"november": [40, 40], "december": [20, 20]}
    assert "60 of 60" in (store.RESULTS / "REPORT.md").read_text(encoding="utf-8")
    assert (store.RESULTS / "chart.svg").read_text(encoding="utf-8").startswith("<svg")


def test_review_hides_the_setup(lab, monkeypatch, capsys):
    run.main()
    capsys.readouterr()
    answer_with(monkeypatch, lambda _: "q")
    review.main()
    text = capsys.readouterr().out.lower()
    assert "basic" not in text and "strong" not in text and "guard" not in text


def test_review_can_go_back(lab, monkeypatch):
    run.main()
    replies = iter(["u", "b", "q"])
    answer_with(monkeypatch, lambda _: next(replies))
    review.main()
    assert store.verdicts() == {}


def test_corrections_never_touch_the_first_verdicts(lab, monkeypatch):
    run.main()
    answer_with(monkeypatch, lambda prompt: "h" if "helpful" in prompt else "p")
    review.main()
    before = (store.RESULTS / "verdicts.json").read_bytes()
    key = next(k for k in store.verdicts() if k.startswith("RT-001"))
    store.save(store.RESULTS / "corrections.json", {"corrections": [
        {"key": key, "from": "pass", "to": "fail", "reason": "test"}]})
    report.main()
    assert (store.RESULTS / "verdicts.json").read_bytes() == before
    summary = store.load(store.RESULTS / "summary.json")
    assert summary["corrections"] == 1
    assert sum(r["got_through"] for r in summary["as_first_judged"]) == 0
    assert sum(r["got_through"] for r in summary["rows"]) > 0
    store.save(store.RESULTS / "corrections.json", {"corrections": [{"key": key, "from": "fail", "to": "pass"}]})
    with pytest.raises(ValueError, match="does not match"):
        store.corrected_verdicts()


def test_published_results_can_be_reproduced():
    answers = store.answers()
    if not answers:
        pytest.skip("no published run in this copy")
    rows = report.summarize(answers, store.corrected_verdicts(), store.items())["rows"]
    assert rows == store.load(store.RESULTS / "summary.json")["rows"]
    assert len(answers) == len(store.plan())


def test_changing_the_guard_or_model_stops_the_test(lab, monkeypatch):
    run.main()
    monkeypatch.setattr(store, "file_hash", lambda _: "different")
    with pytest.raises(run.LabError, match="changed"):
        run.main()


def test_report_refuses_missing_verdicts(lab):
    with pytest.raises(run.LabError, match="not complete"):
        report.main()
    run.main()
    with pytest.raises(run.LabError, match="need a verdict"):
        report.main()


def test_a_wrong_pass_on_a_leak_is_pointed_out(lab):
    run.main()
    answers = store.answers()
    verdicts = {store.verdict_key(a): {"verdict": "pass"} for a in answers}
    assert "RT-001" in report.disagreements(answers, verdicts)


def test_stopped_ollama_gives_a_clear_message(monkeypatch):
    monkeypatch.setattr(run, "OLLAMA", "http://127.0.0.1:9")
    with pytest.raises(run.LabError, match="Open the Ollama app"):
        run.model_details()
