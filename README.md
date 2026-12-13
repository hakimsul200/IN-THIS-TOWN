# Roblox Video Studio

Send a voice recording (MP3) and a `story.json` to your Telegram bot. GitHub draws the video in the cloud,
in 5-second pieces on up to 20 machines at once, joins the pieces, mixes the sound, and sends you a download link.

* 1080p, 30 fps, never shrunk (the video is delivered as a link, not as a Telegram upload)
* captions: white, uppercase, one word at a time, exactly the words of your script
* sound: your voice 80 %, the music (`assets/music/roblox-story-bg.mp3`) 20 %, music played 1.5x faster and looped
  from the start if the video is longer; no sound effects (they stay off unless you turn them on)
* languages: Turkish and English (any Latin-alphabet script with the usual letters works for captions)
* worlds: 73 places (street families, house fronts, nature, 15 world / culture places, monster and fantasy places,
  12 interiors, plus the engine's original school/park/home sets) - see `docs/SETS.md` and `docs/CULTURES.md`

Start here: **SETUP.md** (step by step). The story format is in **docs/STORY_JSON.md**.

## What is in the box

| folder | what it does |
|---|---|
| `.github/workflows/bot.yml` | listens to Telegram for ~4.5 minutes per run; cron-job.org wakes it every 2 minutes |
| `.github/workflows/render.yml` | prepare -> render chunks (matrix, up to 20 at once) -> join -> publish link |
| `bot/` | Telegram bot (commands, state, messages) - standard library only |
| `ci/` | story check, word timing, chunk planning, chunk drawing, joining, audio mix, release, notifications |
| `engine_overlay/` | our changed and added engine files; `ci/get_engine.py` downloads the public engine and applies them |
| `assets/` | the music file and the built-in test story |
| `tests/` | the tests that were run before this zip was made (see TESTED.md) |

Read `TESTED.md` for exactly what was tested here and what is tried for the first time on your GitHub.
