"""Tell Telegram the plan (or what is wrong) and hand the chunk list to the matrix."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tg import say  # noqa: E402


def main():
    prep = json.load(open(sys.argv[1], encoding="utf-8"))
    chat = sys.argv[2]
    if not prep.get("ok"):
        errs = "\n".join(f"• {e}" for e in prep.get("errors", [])[:10])
        say(chat, f"❌ story.json çizilemiyor:\n{errs}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write("matrix=" + json.dumps(prep.get("matrix", [])) + "\n")


if __name__ == "__main__":
    main()
