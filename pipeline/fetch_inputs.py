"""Get story.json and the voice into work/ (from Telegram), or the built-in test story."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tg import say, tg  # noqa: E402
from common import ROOT  # noqa: E402


def main():
    work = sys.argv[1] if len(sys.argv) > 1 else "work"
    chat = os.environ.get("IN_CHAT", "")
    os.makedirs(work, exist_ok=True)
    if os.environ.get("IN_TEST") == "true":
        shutil.copy(os.path.join(ROOT, "tests", "data", "story_test.json"), os.path.join(work, "story.json"))
        return
    token = os.environ["TELEGRAM_TOKEN"]
    for fid, name in ((os.environ.get("IN_STORY", ""), "story.json"), (os.environ.get("IN_VOICE", ""), "voice.audio")):
        if not fid or not tg.download(token, fid, os.path.join(work, name)):
            say(chat, f"⚠️ {name} Telegram'dan indirilemedi. Dosyayı yeniden gönder.")
            sys.exit(1)


if __name__ == "__main__":
    main()
