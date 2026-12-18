# AI Mini-Project: Meeting Notes → Action Items (JSON)

## 1. Problem (one line)
Meeting notes are messy, and people forget who agreed to do what by when; I want an AI that turns raw notes into a clean, machine-readable list of action items.

## 2. Solution: how it works
1. Input: a plain-text meeting note (`tests/*.txt`).
2. `extractor.py` inserts the note into a prompt template (`prompts/v1.txt` or `prompts/v2.txt`).
3. The prompt is sent to Claude (API), or pasted manually into an AI chat if no API key is available.
4. The reply is saved to `outputs/<version>/<test>.json`.
5. `evaluate.py` checks each output automatically and writes `results_<version>.md`.

### Prompts used
- **v1 (baseline):** one line asking for action items as JSON. See `prompts/v1.txt`.
- **v2 (improved):** adds rules (use only the notes, owner must appear in the notes or be "Unassigned", due date or null, empty list if none, raw JSON only) and a fixed schema. See `prompts/v2.txt`.

## 3. Working demo
Sample input (`tests/t1.txt`):

```
Weekly sync - 12 Dec. Attendees: Priya, Arjun, Meena.
Priya will send the revised budget to finance by Friday.
Arjun to fix the login bug before the release on 20 Dec.
Meena will book the venue for the offsite. No date decided.
We agreed the next sync is Monday.
```

Sample output: **TODO: paste the real output you got from running v2 on t1 here.**

How to run:
```bash
pip install anthropic          # only for API mode
export ANTHROPIC_API_KEY=...   # only for API mode
python extractor.py --version v1 --all
python evaluate.py --version v1
python extractor.py --version v2 --all
python evaluate.py --version v2
```
No API key? Use `--prompt-only`, paste each prompt into a chat AI, and save each reply as `outputs/v1/t1.json`, etc.

## 4. Testing (v1 baseline)
Test cases (5): clear notes (t1), unowned task (t2), no action items at all (t3), multiple tasks per person plus a passive sentence (t4), mixed Hindi-English (t5).

| Prompt | Passed | Failed |
|---|---|---|
| v1 | TODO | TODO |

Failure observations (from `results_v1.md`): **TODO: for each failed case, write what went wrong and why you think so.**

## 5. Improvement
Change made: v1 → v2 (added explicit rules and schema).
Re-test result:

| Prompt | Passed | Failed |
|---|---|---|
| v2 | TODO | TODO |

Did it improve? **TODO: report honestly, including any case that got worse or still fails.**

## 6. Responsible AI
| Risk | Check applied |
|---|---|
| Hallucinated owners or tasks | `evaluate.py` rejects any owner not present in the notes (except "Unassigned"); t3 tests that nothing is invented when there are no actions |
| Wrong deadlines | Prompt says copy the deadline as written; test cases check deadline present/absent |
| Privacy: real meeting notes may contain confidential names or business data | Only made-up sample notes are used in this repo; real notes should not be sent to a public AI tool without permission |
| Output not parseable | Strict JSON check; fenced or chatty replies count as failures |
| Over-trusting the result | A human must read the extracted list before sending it to the team |

## 7. My implementation and contribution
**TODO: 3-5 sentences in your own words: what you wrote, what the AI wrote, what you changed, what you tested yourself.**
