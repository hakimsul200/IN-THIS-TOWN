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
        say(chat, f"❌ story.json çizilemiyor:\n{errs}\n\nDüzeltilmiş JSON'u ve sesi yeniden gönder.")
    else:
        mins = int(prep["seconds"] // 60), int(prep["seconds"] % 60)
        txt = (f"🎬 Çizim başladı.\n🎞 {prep['frames']} kare, {len(prep['chunks'])} parça ({prep['width']}×{prep['height']}, {prep['fps']} fps)\n"
               f"🕐 Video süresi: {mins[0]}:{mins[1]:02d} • {prep['shots']} sahne (en kısa {prep['shot_min']:.2f} sn, en uzun {prep['shot_max']:.2f} sn)\n"
               "⏳ Süre tahmini ilk parça bitince gelecek.\n\nTelegram'ı kapatabilirsin; bitince link gelecek. Durum için /status.")
        if prep.get("fixes"):
            txt += f"\n\nℹ️ story.json'da {prep['fixes']} küçük sorun otomatik düzeltildi (çizim durmaz)."
        if prep.get("has_voice") and prep["script_words"] and prep["words"] < 0.7 * prep["script_words"]:
            txt += "\n\n⚠️ Seste senaryodan epey az kelime var; altyazı seste duyulana göre yazılacak."
        say(chat, txt)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write("matrix=" + json.dumps(prep.get("matrix", [])) + "\n")


if __name__ == "__main__":
    main()
