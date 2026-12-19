# Neyi denedik, neyi denemedik

Bu zip bir sohbet ortamında (1 çekirdek, internet kısıtlı, GitHub ve Telegram yok) yazıldı.

**Denendi ve çalıştı**
- Hikaye motoru: story.json → mekân/nesne/karakter çizimi, kamera hareketleri, 20 hareket (yürü, koş, el salla, otur, uyu, düş, çal, vur…) – gerçek kareler çizildi
- Yazılımla çizim (ekran kartsız) tam görüntü kalitesinde çıktı
- Bir parçanın çizilmesi (49 kare), parçaların birleşmesi, müzik+ses karışımı (ses 0,8, müzik 0,2 × 1,5 hız), çıkan mp4'ün süresi
- Altyazı: büyük harf, Türkçe İ/ı/Ş/Ğ, Arapça (sağdan sola), Kiril; yer ve font
- Sahne planı: her kesim 0,5–1,0 sn; nesne söylenen kelimede kamerada; yürüyüş kesimler arasında sürer
- Ses–metin eşleştirme mantığı (sahte kelime zamanlarıyla), story.json denetimi/otomatik düzeltme, bot komutları ve dosya akışı, 24 saat silme mantığı (sahte Telegram/GitHub ile) – `python -m unittest discover -s tests`
- İş akışı dosyalarının YAML geçerliliği, npm kilit dosyası

**Denenemedi (ilk /test'te ortaya çıkar)**
- GitHub Actions'ta gerçek çalıştırma (iş akışları, apt paket adları, Chrome indirme, önbellekler, release yükleme)
- Telegram ile canlı konuşma
- Whisper ile gerçek ses çözme (model internetten iniyor; burada indirilemedi). Çözülemezse sistem süreleri eşit dağıtır ve bunu Telegram'da bildirir.
- 2K 60 fps'in gerçek makinelerdeki süresi. `/test` kare başına süreyi ölçüp kaba tahmin verir; ilk gerçek videoda süre bu tahminden farklı çıkabilir.
