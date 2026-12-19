"""pipeline scripts reuse the bot's Telegram helper"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tgbot"))
import messages as M  # noqa: E402
import tg  # noqa: E402


def say(chat, text):
    token = os.environ.get("TELEGRAM_TOKEN", "")
    if token and chat:
        tg.send(token, chat, M.wrap(text))
    print(text)
