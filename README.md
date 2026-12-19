# IN THIS TOWN – blok hikaye video fabrikası

Telegram'a **ses kaydı (MP3)** + **story.json** gönder → GitHub Actions (20 makine) videoyu çizer → Telegram'a **indirme linki** gelir.

- Görüntü: blok karakterli 3D stil (Remotion + three.js, ekran kartı gerekmez), **2K (1440×2560) 60 fps**
- Her **0,5–1 sn'de bir sahne** değişir; kamera hiç durmaz; senaryoda bir nesne söylenince o kelimede kamera o nesneyi gösterir
- Altyazı: seste ne söylendiyse o, **hepsi BÜYÜK HARF**, hep aynı font (Montserrat ExtraBold Italic; Arapça için Cairo), beyaz, siyah kenarlıklı, kadrajın ~%17,6 üstünde
- Ses: senin sesin %80, müzik %20 (müzik 1,5× hızlı, gerekirse başa sarar, sonda kısılır)
- Video yalnızca **link** olarak gelir; ilk indirmeden 24 saat sonra otomatik silinir (hiç indirilmezse 10 gün)
- Bot komutları: /start /status /test /cancel /clear /devam /log

Klasörler
- `.github/` iş akışları (bot.yml, render.yml) ve kurulum eylemi
- `tgbot/` Telegram botu · `pipeline/` ses hizalama, sahne planı, birleştirme, link
- `studio/` Remotion çizici (`studio/src/story/` hikaye motoru, `studio/config/` altyazı ve kalite ayarları)
- `docs/STORY_FORMAT.md` story.json biçimi · `SETUP.md` kurulum · `TESTED.md` neyin denendiği
