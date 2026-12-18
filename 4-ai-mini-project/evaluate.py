"""Score saved outputs against tests/expected.json.

Usage: python evaluate.py --version v1
       python evaluate.py --version v2 --outputs some/other/dir

A test case PASSES only if all checks pass:
  1. output is pure JSON (no code fences or extra text)
  2. schema is {"action_items": [{"task", "owner", "due"}, ...]}
  3. no hallucinated owner (owner appears in the notes, or is "Unassigned")
  4. the (owner, has-deadline) pairs match tests/expected.json exactly
"""
import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).parent


def check(notes: str, raw: str, expected: list) -> str | None:
    """Return None if the case passes, otherwise the failure reason."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return "not pure JSON (code fence, extra text or invalid syntax)"

    items = data.get("action_items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return 'missing "action_items" list'
    for it in items:
        if not isinstance(it, dict) or not {"task", "owner", "due"} <= it.keys():
            return "item missing task/owner/due"

    for it in items:
        owner = str(it["owner"])
        if owner != "Unassigned" and owner.lower() not in notes.lower():
            return f"hallucinated owner: {owner}"

    got = sorted((str(i["owner"]), bool(i["due"]) and str(i["due"]).lower() != "null") for i in items)
    want = sorted((e["owner"], e["has_due"]) for e in expected)
    if got != want:
        return f"wrong items: got {got}, expected {want}"
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--outputs", help="override outputs directory")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.outputs) if args.outputs else ROOT / "outputs" / args.version
    expected = json.loads((ROOT / "tests" / "expected.json").read_text(encoding="utf-8"))

    rows, passed = [], 0
    for name, exp in expected.items():
        out_file = out_dir / f"{name}.json"
        if not out_file.exists():
            rows.append((name, "MISSING", "no output file"))
            continue
        notes = (ROOT / "tests" / f"{name}.txt").read_text(encoding="utf-8")
        reason = check(notes, out_file.read_text(encoding="utf-8").strip(), exp)
        if reason is None:
            passed += 1
            rows.append((name, "PASS", ""))
        else:
            rows.append((name, "FAIL", reason))

    total = len(expected)
    lines = [f"# Results for prompt {args.version}", "", f"**{passed} passed, {total - passed} failed, out of {total}**", "",
             "| Test | Result | Failure reason |", "|---|---|---|"]
    lines += [f"| {n} | {r} | {why} |" for n, r, why in rows]
    report = "\n".join(lines) + "\n"
    print(report)
    (ROOT / f"results_{args.version}.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
