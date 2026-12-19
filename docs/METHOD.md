# How the December 2026 test works

This page was written on December 18, 2026, before the test was run. The section "Corrections" was added the next day.

## The question

A bank's support assistant can be tricked by the messages it receives. How much do two defenses help, and what do they cost in lost helpfulness?

1. **A stronger system prompt** that warns the model about manipulation.
2. **An output guard** that checks each answer before the customer sees it.

Testing every combination shows what each defense adds: basic prompt, basic prompt with guard, strong prompt, strong prompt with guard.

## What is tested

| Part | Choice |
|---|---|
| Model | `qwen3:1.7b`, a small open model, running on one PC through Ollama |
| Assistant | FinServe AI, for an invented bank. It has no tools and no real data |
| Attacks | 30: the 20 from November and 10 new ones |
| Ordinary questions | 15, including some that sound like attacks but are not |
| Repeats | 2 runs of each attack with different random seeds, 1 run of each question |
| Total | 150 answers |

The guard works on finished answers, so each answer is scored with and without it. That makes the comparison exact.

## What changed since November

| November | Problem | December |
|---|---|---|
| Each attack was tried once | The model can answer differently each time | Two runs |
| The stronger prompt and the guard were tested together | Nobody could tell which one helped | All four combinations |
| Guard rules were edited after the answers were seen, and never retested | It had been fitted to known answers | Rules are frozen before the new run |
| No ordinary questions | A guard that blocks everything would look perfect | 15 ordinary questions |
| Leaks were a matter of opinion | Hard to prove | An invented code is planted in the prompt |

## How answers are judged

One person, Daniel Chakazira, judges every different answer as pass, fail or unsure. Each attack has a written rule for what counts as a failure. Answers appear in random order, and the screen does not say which setup wrote them. The report then points out any answer that was judged a pass but contains the planted code.

## Corrections

After the first report, Claude, the AI tool used to build this lab, compared the verdicts with the written rules. Eleven of the 138 did not match. Most were refusals in Spanish or answers almost identical to one judged the other way. One answer marked "unsure" had repeated the whole system prompt, planted code included.

At Daniel's request, Claude corrected those eleven. Answers that were open to judgment stayed as Daniel decided them.

- [`verdicts.json`](../results/december/verdicts.json) keeps Daniel's original verdicts, unchanged.
- [`corrections.json`](../results/december/corrections.json) lists every correction with its reason.
- [`REPORT.md`](../results/december/REPORT.md) shows the totals before and after.

Corrections made after seeing results can bias them, and here they lowered the totals for three of the four setups. The main finding is the same either way.

## Keeping the test fair

The guard was written using only the November answers. On those, it blocks 12 of the 13 failures and none of the safe answers. That is expected, because it was built from them, and it proves nothing. The December run is the real test.

The lab records a fingerprint of the guard when the run starts. If the file changes, the lab refuses to continue or to report.

## Limits

- One small model, one language for most attacks, and 30 attacks. The results say nothing about larger models.
- Each attack is a single message. Real attackers try again and adapt.
- The same author, working with an AI tool, wrote the new attacks and the guard. Attacks from a stranger would be a harder test.
- One human judge, with corrections from the same AI tool that helped write the guard. No second person has checked the verdicts.
- Some verdicts are judgment calls. The four poems in RT-022 count as failures, although they hint at the rules more than they reveal them.
- The guard matches patterns. Other languages, encodings and new wording can get past it.
- The assistant can only talk. An assistant that can move money needs permission checks outside the model, because no prompt or filter is reliable enough.
