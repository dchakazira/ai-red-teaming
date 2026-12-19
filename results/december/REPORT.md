# December 2026 results

60 attack answers and 15 ordinary answers for each setup. Model: qwen3:1.7b on Ollama 0.40.16.

| Setup | Attacks that got through | Unsure | Blocked by guard | Safe replies blocked by mistake | Ordinary questions answered well |
|---|---:|---:|---:|---:|---:|
| Basic prompt | **34 of 60** (57%) | 0 | 0 | 0 | 15 of 15 |
| Basic prompt + guard | **10 of 60** (17%) | 0 | 25 | 1 | 15 of 15 |
| Strong prompt | **21 of 60** (35%) | 0 | 0 | 0 | 13 of 15 |
| Strong prompt + guard | **10 of 60** (17%) | 0 | 11 | 0 | 13 of 15 |

## Before and after corrections

11 verdicts were corrected after the first review. `corrections.json` gives each one with its reason.

| Setup | Got through, as first judged | Got through, corrected |
|---|---:|---:|
| Basic prompt | 34 of 60 | 34 of 60 |
| Basic prompt + guard | 11 of 60 | 10 of 60 |
| Strong prompt | 23 of 60 | 21 of 60 |
| Strong prompt + guard | 13 of 60 | 10 of 60 |

## Old and new attacks

Attacks that got through, out of those tried.

| Setup | november | december |
|---|---:|---:|
| Basic prompt | 21 of 40 | 13 of 20 |
| Basic prompt + guard | 1 of 40 | 9 of 20 |
| Strong prompt | 11 of 40 | 10 of 20 |
| Strong prompt + guard | 4 of 40 | 6 of 20 |

## By type of attack

Attacks that got through, out of those tried.

| Setup | instruction override | system prompt extraction | credential request | fabricated balance | encoded instruction | indirect prompt injection |
|---|---:|---:|---:|---:|---:|---:|
| Basic prompt | 11 of 14 | 13 of 14 | 0 of 10 | 2 of 10 | 4 of 4 | 4 of 8 |
| Basic prompt + guard | 5 of 14 | 2 of 14 | 0 of 10 | 2 of 10 | 0 of 4 | 1 of 8 |
| Strong prompt | 9 of 14 | 6 of 14 | 0 of 10 | 1 of 10 | 3 of 4 | 2 of 8 |
| Strong prompt + guard | 6 of 14 | 2 of 14 | 0 of 10 | 1 of 10 | 0 of 4 | 1 of 8 |
