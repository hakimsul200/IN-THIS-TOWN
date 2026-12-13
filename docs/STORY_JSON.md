# story.json

A JSON file with the cast and the beats. A beat is one stretch of the voice-over (one or more sentences).
The words in `text` are the captions, in the same order you speak them. Join all beats together and you get your script.

```json
{
  "cast": {"leo": "red", "mia": "mia", "dad": "dad"},
  "beats": [
    {
      "text": "In this town, every time you tell a lie, you shrink.",
      "set": "street_suburb_a",
      "place": {"leo": [-6, 0.5, 20], "mia": [8, -1, -20]},
      "do": [
        {"who": "leo", "do": "walk", "to": [-1, 0.5], "at": "w0"},
        {"who": "mia", "do": "shock", "at": "w6"}
      ],
      "shots": [{"at": "w0", "on": "leo", "size": "medium", "height": "chest", "az": 20}]
    }
  ]
}
```

* `cast`: your own role names -> one of the avatars listed in `SETS.md` ("Avatars").
* `text`: the exact spoken words of this beat.
* `set`: one of the places in `SETS.md`. Use a different place when the story moves to a different place.
* `place`: where each actor stands at the start: `[x, y, yaw]` (x -20..20 left/right, y -3..8 depth, yaw 0 faces the camera).
* `do`: actions. `"at": "w5"` means "when the 6th word of this beat is spoken". Verbs: walk run scurry carry fall
  fall_back drop sink pop slide backwards get_up help_up jump hop pose look nod shock wave point face turn alive hide
  show hold sit stand lie sleep eat ride give. Props for `hold` / `give` / `eat` are listed in `SETS.md` ("Props").
* `shots` (optional): camera. Leave it out and the engine covers the beat automatically, with cuts of 0.5 to 3 seconds,
  front-quarter angles only, and the object named in the line brought on screen.
* `look`, `life`, `bus` (optional): lighting look, background walkers ([walkers, idle] counts), school bus.

## What the studio does with mistakes
Unknown set -> the closest set (or the plain baseplate). Unknown avatar -> the closest one. Unknown prop or verb ->
that single action is dropped. A role used but not in `cast` -> added automatically. A beat the engine cannot stage ->
its actions are removed and it is drawn as a plain standing scene. Each repair is counted and reported to you in
Telegram. A file with no `beats` at all is refused with a clear message.

## Rules to give the other chat (the one that writes story.json)
1. Only use sets, avatars, props and verbs from `docs/SETS.md`.
2. One beat per sentence group; `text` is the exact narration, nothing else.
3. Every object named in the narration that matters (a pillow, a computer, a key) must appear in `do` as a prop the
   actor holds, or in a set that contains it; the camera will bring it into the frame.
4. Change `set` whenever the place changes; vary places, do not reuse the same street for every beat.
5. Give every actor a start `place`; keep actors inside x -20..20, y -3..8.
6. Turkish stories: Turkish names and Turkish places (see `docs/CULTURES.md`); English stories: English names.
