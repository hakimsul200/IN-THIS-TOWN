"""After prepare: measure real drawing speed, send the time estimate to Telegram, write the chunk matrix for GitHub."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import estimate  # noqa: E402
import notify  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import messages as M  # noqa: E402


def main(prepared, chat, work):
    info = C.load_json(prepared)
    if not info.get("ok"):
        notify.send(chat, M.fatal_story(info.get("fatal", "?")))
        return 1
    spf = estimate.seconds_per_frame(info, work) or float(os.environ.get("STUDIO_FALLBACK_SPF", "40"))
    mins = estimate.minutes(info, spf)
    notify.send(chat, M.estimate(info["frames"], len(info["chunks"]), mins, len(info.get("report", []))))
    out = os.environ.get("GITHUB_OUTPUT")
    line = "matrix=%s\nminutes=%.0f\n" % (json.dumps([c["id"] for c in info["chunks"]]), mins)
    if out:
        open(out, "a").write(line)
    else:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
