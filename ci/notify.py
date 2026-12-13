"""Send a Telegram message from inside a workflow:  python ci/notify.py CHAT "text"   (needs TELEGRAM_TOKEN)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import messages as M  # noqa: E402
import tg  # noqa: E402


def send(chat, text):
    tg.send(os.environ["TELEGRAM_TOKEN"], chat, M.wrap(text))


if __name__ == "__main__":
    send(sys.argv[1], sys.argv[2])
