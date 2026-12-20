# Kurulum (eski depoyu ezerek)

0. **`.github` klasörü sürükle-bırak ile yüklenmez** (GitHub web yüklemesi nokta ile başlayan klasörleri atlar). Üç dosyayı elle yapıştır: GitHub'da `.github/workflows/bot.yml` → kalem (Edit) → hepsini seç, sil → `bot.yml` içeriğini yapıştır → Commit. Aynısını `render.yml` ve `.github/actions/setup/action.yml` (içerik: `setup-action.yml`) için yap. Bunu yapmazsan eski sistem çalışmaya devam eder.
1. Zip'i aç. İçindeki **tüm dosya ve klasörleri** (`.github` dahil) GitHub'da deponun ana sayfasında **Add file → Upload files** ile sürükle, commit et. Aynı isimli dosyaların üstüne yazar.
   (Dosya sayısı 100'ün altında; GitHub web yüklemesi bunu kaldırır.)
2. `SIL.txt` içindeki eski klasörleri/dosyaları sil (zorunlu değil: çalışmaya engel olmazlar, sadece çöp). Silmek için dosyayı aç → ⋯ → Delete.
3. **Ayarlar aynı kalır** – yeniden girmene gerek yok:
   - Settings → Secrets → `TELEGRAM_TOKEN`
   - Settings → Variables → `TOKEN_EXPIRES` (mesaj altındaki "GitHub token bitiş" satırı)
   - cron-job.org görevi `bot.yml` iş akışını çağırmaya devam eder (workflow dosya adları değişmedi)
4. Depo **public** olmalı (standart makineler 4 çekirdek ve dakika sınırı yok; "ilk indirmeden 24 saat sonra silme" de release linkleriyle çalışır).
5. Settings → Actions → General → *Workflow permissions* = **Read and write permissions**.
6. Telegram'da `/test` yaz. İlk çalıştırmada Remotion Chrome'u ve Whisper modelini indirir (birkaç dakika), sonra önbellekten gelir. Test bitince link ve **kaba süre tahmini** gelir.
7. Gerçek video: sırayla `story.json` ve MP3 gönder (sıra önemli değil). İkisi gelince çizim kendiliğinden başlar.

Altyazı konumu/boyutu: `studio/config/caption.json`. Kalite/süre ayarları: `studio/config/render.json` (örn. `final.samples`, `final.fps`). Müzik dosyasını değiştirmek için `assets/music/roblox-story-bg.mp3` üstüne yaz.

Sorun olursa: `/log` (hangi adım takıldı), `/devam` (takılan parçaları yeniden dene), `/cancel`, `/clear`.
