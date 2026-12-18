"""Meeting-notes -> action-items extractor.

Usage:
  # Option A: call the Claude API (needs ANTHROPIC_API_KEY and `pip install anthropic`)
  python extractor.py --version v1 --all
  python extractor.py --version v2 tests/t1.txt

  # Option B: no API key. Print the prompt, paste it into any AI chat,
  # then save the reply as outputs/<version>/<test>.json
  python extractor.py --version v2 --prompt-only tests/t1.txt
"""
import argparse
import os
import pathlib

ROOT = pathlib.Path(__file__).parent


def build_prompt(version: str, notes: str) -> str:
    template = (ROOT / "prompts" / f"{version}.txt").read_text(encoding="utf-8")
    return template.replace("{notes}", notes.strip())


def call_api(prompt: str) -> str:
    import anthropic  # imported here so --prompt-only works without it

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    msg = client.messages.create(
        model=os.environ.get("MODEL", "claude-haiku-5-5"),
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="prompt version, e.g. v1 or v2")
    ap.add_argument("--all", action="store_true", help="run every file in tests/")
    ap.add_argument("--prompt-only", action="store_true", help="print prompt, do not call API")
    ap.add_argument("files", nargs="*", help="meeting-notes .txt files")
    args = ap.parse_args()

    files = sorted((ROOT / "tests").glob("*.txt")) if args.all else [pathlib.Path(f) for f in args.files]
    if not files:
        ap.error("give at least one notes file or use --all")

    out_dir = ROOT / "outputs" / args.version
    out_dir.mkdir(parents=True, exist_ok=True)

    for path in files:
        prompt = build_prompt(args.version, path.read_text(encoding="utf-8"))
        if args.prompt_only:
            print(f"===== {path.name} =====\n{prompt}\n")
            continue
        reply = call_api(prompt)
        (out_dir / f"{path.stem}.json").write_text(reply, encoding="utf-8")
        print(f"{path.name}: saved outputs/{args.version}/{path.stem}.json")


if __name__ == "__main__":
    main()
