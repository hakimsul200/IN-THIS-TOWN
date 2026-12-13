"""Every message the bot sends (Turkish). One place so the wording is easy to change."""
import os


def footer():
    exp = os.environ.get("TOKEN_EXPIRES", "").strip()
    return ("\n\n<i>🔑 GitHub token bitiş: %s</i>" % exp) if exp else ""


def wrap(text):
    return text + footer()


START = ("🎬 <b>Roblox Video Botu</b>\n\n"
         "Sırayla gönder: <b>ses kaydı (MP3)</b> ve <b>story.json</b>. İkisi de gelince çizim kendiliğinden başlar.\n\n"
         "/status – genel ilerleme\n/test – kısa test videosu\n/cancel – çizimi durdur\n"
         "/clear – bekleyen dosyaları ve sırayı sil\n/devam – takılan işi sürdür\n/log – son hatanın nedeni")
GOT_VOICE = "🎙 Ses kaydı alındı."
GOT_STORY = "📄 story.json alındı."
WAIT_OTHER_VOICE = "Şimdi story.json dosyasını gönder."
WAIT_OTHER_STORY = "Şimdi ses kaydını (MP3) gönder."
NO_JOB = "Çalışan iş yok."
CLEARED = "🧹 Bekleyen dosyalar ve sıra silindi."
CANCELLED = "⏹ Çizim durduruldu."
BAD_FILE = "Bu dosyayı tanıyamadım. Ses için MP3/WAV/M4A, hikâye için story.json gönder."
ALREADY_RUNNING = "Zaten bir çizim sürüyor. /status ile bak ya da /cancel ile durdur."
NO_FAILED = "Takılan iş yok."
RESUMED = "▶️ Takılan parçalar yeniden başlatıldı."
STARTING = "🎬 Çizim başlıyor.\n⏳ Tahmini süre hesaplanıyor…"


def estimate(frames, chunks, minutes, repairs):
    h, m = divmod(int(round(minutes)), 60)
    t = ("%d sa %d dk" % (h, m)) if h else ("%d dk" % m)
    s = "🎬 Çizim başladı.\n🎞 %d kare, %d parça\n⏳ Tahmini süre: <b>~%s</b>\n\nTelegram'ı kapatabilirsin; bitince link gelecek. Durum için /status." % (frames, chunks, t)
    if repairs:
        s += "\n\nℹ️ story.json'da %d küçük sorun otomatik düzeltildi (çizim durmaz)." % repairs
    return s


def progress(pct):
    return "⏳ %%%d bitti, %%%d kaldı" % (pct, 100 - pct)


def status(done, total, pct, state):
    bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
    return "🎬 Genel ilerleme: <b>%%%d</b>\n%s\n%d / %d parça bitti (%s)" % (pct, bar, done, total, state)


def final(link, minutes_taken, size_mb):
    return ("✅ <b>Video hazır!</b>\n\n🔗 %s\n\n1080p • 30 fps • %.0f MB • çizim süresi ~%d dk\n"
            "Link birkaç gün açık kalır, indirmeyi unutma.") % (link, size_mb, minutes_taken)


def failed(why):
    return "❌ Çizim tamamlanamadı: %s\n/devam yaz ya da ayrıntı için /log." % why


def fatal_story(why):
    return "❌ story.json kullanılamadı: %s\nDüzeltip tekrar gönder." % why
