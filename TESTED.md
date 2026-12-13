# What was tested before this zip was made - and what was not

Environment of the tests: Ubuntu 24.04 sandbox, 1 CPU, 4 GB RAM, no GPU, Python 3.11, Blender 5.0.0 (the `bpy`
pip package that `requirements.txt` installs), ffmpeg. Tests were run on a clean copy of this exact folder, with
only `requirements.txt` installed and the engine downloaded with `ci/get_engine.py`.

## Tested and passing
| Part | How it was tested |
|---|---|
| Engine download | `ci/get_engine.py` downloads the public Town Story Engine at the pinned commit, applies `engine_overlay` and generates the added places; the result is identical to the engine used in all other tests |
| Word timing (Turkish + English captions) | `tests/test_align.py`: each word synthesised alone so true times are known. Turkish mean error 0.07 s (max 0.30 s), English 0.13 s (max 0.48 s). A real human voice was not measured. |
| story.json repair | `tests/test_validate.py`: unknown set / avatar / prop / verb, `who` as an object (the old `unhashable dict` crash), missing text, no beats, Turkish letters |
| Telegram bot | `tests/test_bot.py` against a fake Telegram + fake GitHub server: owner lock, /start /status /test /cancel /clear /devam /log, files in any order, pasted JSON, bad files, progress %, state kept through the GitHub contents API |
| Workflow helper scripts | `tests/test_ci_scripts.py`, `tests/test_pipeline_scripts.py`: link message, old release cleanup, 25/50/75 % messages, failure message, Telegram file download, fatal story message, estimate math |
| Chunked render, real Blender | clean copy, built-in `/test` story: prepare -> time estimate from 3 measured frames -> 4 chunks drawn one by one -> joined -> sound mixed. Result: 15.9 s video with street / school / hallway places, one-word white captions, establishing shot on every new place. Run at 216x384, 8 fps, 2 samples (that is the speed this sandbox can do). |
| Audio mix | 80 % voice / 20 % music (about 12 dB apart), music 1.5x faster, looped seamlessly (tested over 220 s) |
| The 54 added places | every one builds and renders without error (contact sheets checked by eye); interiors checked with the camera-side wall cut away |
| Camera | measured with the engine's own check: faces turned away from the lens and bodies in front of the lens are repaired automatically; a kitchen beat that showed the back of a head went from BACK to "ok" |
| Workflow YAML | `actionlint` reports no errors for `bot.yml` and `render.yml` |

## NOT tested here (first real run happens on your GitHub)
* The workflows themselves running on GitHub (artifacts, matrix of 20, release upload with `gh`, cron-job.org wake-up).
* The real Telegram servers (only a fake one was used).
* Drawing speed at 1080x1920 on GitHub's machines. The bot measures it on the first real run and writes the estimate.
* Real human voice timing accuracy.
* `story.json` files written by your other chat: the format used here is the engine's plan format (docs/STORY_JSON.md).

## Dependency
* Every render downloads the engine from https://github.com/CocajolaOffical/town-story-engine (commit pinned in `ci/get_engine.py`). If that repository is ever deleted or made private, renders stop until the engine is supplied another way.

## Known gaps
* No separate costumes (robes, headscarves, fezzes): the 33 avatars are fixed. Culture comes from places, names, story.
* Animals and monsters exist only as scenery inside places, not as movable actors.
* The engine's "line names an object -> object on screen" check does not know the new places' words yet; the camera
  rules (new place starts with a wide shot, front-quarter angles, 0.5-3 s cuts) are what keep the place visible.
* A render that crosses two actors' paths (they swap sides) can still overlap in the middle; it is reported, not fixed.
