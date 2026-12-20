"""All texts the bot sends (Turkish). Every message ends with the token-expiry line when TOKEN_EXPIRES is set."""
import os
import html

TOKEN_EXPIRES = os.environ.get("TOKEN_EXPIRES", "").strip()

START = (
    "🎬 <b>Blok Hikaye Botu</b>\n\n"
    "Sırayla gönder: <b>ses kaydı (MP3)</b> ve <b>story.json</b>. İkisi de gelince çizim kendiliğinden başlar.\n\n"
    "/status – genel ilerleme\n/test – kısa test videosu\n/cancel – çizimi durdur\n/clear – bekleyen dosyaları ve sırayı sil\n"
    "/devam – takılan işi sürdür\n/log – son hatanın nedeni"
)
NEED_VOICE = "📄 story.json alındı. Şimdi ses kaydını (MP3) gönder."
NEED_STORY = "🎙 Ses kaydı alındı. Şimdi story.json gönder."
NO_JOB = "Şu an çizilen bir video yok."
BUSY = "⏳ Zaten bir video çiziliyor. Bitmesini bekle ya da /cancel yaz."
TOO_BIG = "⚠️ Dosya 20 MB'tan büyük, Telegram botlara bu boyutu vermiyor. Sesi MP3 olarak gönder."
CLEARED = "🧹 Bekleyen dosyalar ve sıra silindi."
CANCELLED = "🛑 Çizim durduruldu."
NOTHING_TO_RESUME = "Sürdürülecek takılmış bir iş yok."
RESUMED = "🔁 Takılan parçalar yeniden başlatıldı."
STARTING = "🎬 Çizim başladı."
GAVE_UP = "❌ Video çizilemedi. /devam yaz, olmazsa /log."


def wrap(text):
    return text + (f"\n\n🔑 <i>GitHub token bitiş: {html.escape(TOKEN_EXPIRES)}</i>" if TOKEN_EXPIRES else "")


def bar(pct, n=10):
    k = int(round(pct / 100 * n))
    return "▓" * k + "░" * (n - k)


def status(pct, done, total, note=""):
    return f"🎬 Genel ilerleme: <b>%{pct}</b>\n{bar(pct)}\n{done} / {total} parça bitti" + (f" ({note})" if note else "")
