"""Tell Telegram that a render stopped:  python ci/failed.py CHAT "reason"."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import messages as M  # noqa: E402
import tg  # noqa: E402

if __name__ == "__main__":
    tg.send(os.environ["TELEGRAM_TOKEN"], sys.argv[1], M.wrap(M.failed(sys.argv[2])))
