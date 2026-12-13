"""Get story.json and the voice recording into work/ (from Telegram, or the built-in test files)."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bot"))
import tg  # noqa: E402


def fetch(work, test, voice_id, story_id, story_text, token):
    os.makedirs(work, exist_ok=True)
    story, voice = os.path.join(work, "story.json"), os.path.join(work, "voice.audio")
    if test:
        shutil.copy(os.path.join(HERE, "..", "assets", "test", "story.json"), story)
        shutil.copy(os.path.join(HERE, "..", "assets", "test", "voice.mp3"), voice)
        return story, voice
    tg.download(token, voice_id, voice)
    if story_id:
        tg.download(token, story_id, story)
    else:
        with open(story, "w", encoding="utf8") as f:
            f.write(story_text)
    return story, voice


if __name__ == "__main__":
    test = os.environ.get("IN_TEST") == "true"
    s, v = fetch(sys.argv[1], test, os.environ.get("IN_VOICE", ""), os.environ.get("IN_STORY", ""), os.environ.get("IN_TEXT", ""), os.environ["TELEGRAM_TOKEN"])
    print(s, v)
