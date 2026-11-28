# The two editing styles

| Style | `style` | Look |
|---|---|---|
| **GTA 6 Neon Style** (default) | `"neon"` | our case-file look: hook plates, case counter, claim plates, stamps, neon borders, punch flash |
| **Vice City Clean Reel** | `"reel"` | clean professional reel: hook line on top (big first, then a slim bar), topic tag, dialogue captions at the bottom, "what's happening" notes, soft motion |

The user picks the style after the sound option. Set it at the top of shorts.json (`"style": "reel"`) or per short.

## Vice City Clean Reel fields

| Field | Meaning |
|---|---|
| `hook` | `["GTA 6 STARTS", "IN PRISON"]`: joined into one line. Big until `hook_until`, then a slim bar at the top |
| `topic` | small tag above the hook, e.g. `"GTA 6 · PROLOGUE"` |
| `notes` | `[{"at": 13, "dur": 4, "text": "Lucia watches the yard from her cell"}]`: short lines for moments with no dialogue (hidden while a caption shows) |
| `cta` | optional, one clean line near the end (`cta_y` to move it) |
| `counter`, `claims` | ignored in this style |

# GTA 6 Neon Style (Pro Shorts / case file / "Evidence Mode")

The premium look: full-screen 9:16 crop (no blurred borders), hook plates, a counter (`THING 03/12`), claim plates with
stamps (`CONFIRMED` / `RUMOR` / `THEORY` / `BUSTED`), word-by-word captions (current word in yellow),
punch-ins with a flash, neon borders, SFX and a -14 LUFS mix. This is the default style for every Short the skill
makes (stream clips and list/fact videos alike). All on-screen text in English.

## Steps

1. Source: for stream clips, the raw clip files clipwatch cut (set `source` per short). For a full video, download it
   in high quality: `RUN clipwatch fetch "<url>"` (up to 4K) and use the `SOURCE` it prints.
2. Pick the moments (clipdesk pending / scan transcript).
3. Write `FOLDER/shorts.json` (format below). One entry per Short, 30-55 s each.
4. QA first: `RUN pro_short "FOLDER/shorts.json" --stills-only`. Look at every `<id>_QA.jpg`. Plates and captions must
   not cover faces or the key action, the crop must keep the subject in frame, and nothing may be cut off at the edges.
   Fix `crop_x`, `hook_y`, claim timing and so on, then run again.
5. Render: `RUN pro_short "FOLDER/shorts.json"` (or `--only <id>`). The output is `<out>/<id>_FINAL.mp4`.

## shorts.json

```json
{
  "source": "C:/.../FOLDER/source.mkv",
  "out": "C:/.../FOLDER/shorts",
  "shorts": [
    {
      "id": "01_six_stars",
      "start": "6:55", "end": "7:34",
      "crop_x": 0.5,
      "crop_rows": [0, 1.0],
      "hook": ["6 STARS", "THE WHOLE MAP HUNTS YOU"], "hook_until": 2.6,
      "counter": ["THING", "12", "12"],
      "claims": [{"at": 14, "dur": 4.5, "kicker": "MAX WANTED LEVEL", "head": "6 STARS", "stamp": "CONFIRMED"}],
      "punches": [21.5],
      "cap_fixes": [["THAT LADY", "THEY'RE LATE"]],
      "vo": [[0.2, "a", "Six stars means the whole map is hunting you."]],
      "cta": ["FOLLOW FOR", "THE FULL DAY 1 PLAN"]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `start` / `end` | position in the source video (`m:ss` or `h:mm:ss`) |
| `crop_x` | 0 = left edge, 0.5 = centre, 1 = right. Or pan steps `[[0, 0.3], [8.5, 0.7]]` ("from 8.5 s on, frame 0.7"), eased |
| `layout` | per short or top level. `"stack"` (user picked **With facecam**) = the streamer's facecam in a panel on top, gameplay below (plates, counter and CTA move under the panel by themselves). `"faceless"` (user picked **Faceless**) = full-screen gameplay with the facecam kept out: the crop slides off it, or it is blurred when a pan can't avoid it. `"full"` = plain crop, no cam check. Missing = config `cam_mode` |
| `cam` | facecam box `[x, y, w, h]` as fractions of the source frame. Found automatically when missing (copy the logged value in to lock it); no steady face found = plain full-screen crop |
| `cam_share` | height share of the facecam panel, default `0.38` (0.3-0.45 looks right). `crop_x` then moves the gameplay part |
| `crop_rows` | part of the height to keep, as fractions, e.g. `[0.06, 0.82]` to skip a burned-in top bar and the source's own captions |
| `hook` | 1-2 lines shown until `hook_until` s |
| `counter` | `[label, n, of]` shown after the hook |
| `claims` | plates at `at` s for `dur` s; `stamp` is optional (CONFIRMED / RUMOR / THEORY / BUSTED). Only stamp facts you checked |
| `punches` | seconds with a quick zoom punch + impact SFX |
| `source` | per short: overrides the top-level `source` (use the raw clip file) |
| `vo` | option 2: `[seconds, "a" (male) / "b" (female), text]`; option 3: `[seconds, "me", text, "path/to/line.wav"]`. Leave it out for in-game sound only |
| `cap_fixes` | `[["WRONG WORDS", "RIGHT WORDS"]]` from the game's on-screen subtitles |
| `cap_script` | `[[t0, t1, "exact subtitle line"], ...]` replaces whisper's words completely |
| `cap_from` | no captions before this second |
| `cta` | 2-line end card for the last ~2.4 s |
| `hook_y`, `cta_y`, `hide_caps_under_hook`, `cta_len` | fine-tuning: move `hook_y` / `cta_y` (0-1920) off faces |
| top level `out_size`, `fps`, `overlay_fps` | `[2160, 3840]` + `60` for 4K 60 fps (overlay drawn sharp at 2x) |

## Style rules

- Hook in the first 1.5 s, one idea per Short, end on a line that loops back to the start.
- Something changes every 1-1.5 s (a punch, a plate, a caption, a pan). Static shots still get the slow push.
- Safe zones: keep text out of the top 220 px and the bottom 380 px (platform UI). Never put a plate on a face.
- Facts: only stamp `CONFIRMED` what an official source confirms. `RUMOR` / `THEORY` for the rest. No invented facts or timestamps.
- No source/credit text on screen (user rule). The creator credits the streamer in the description (`POSTING.md`).
- Palette: coral `#FF5A4E`, teal `#00A9A5`, yellow `#FFC83D`, sand `#FFF6E8`, ink `#14161A`.
  Fonts: Anton (headlines), Inter (labels, captions).
- Captions follow the game's dialogue; the game's on-screen subtitles decide the wording. Never hide those subtitles.
- Hook plates on frame 0 must not sit on a face: check the 0.00 s still and move `hook_y` if needed.
- Claim plates say only what the clip shows ("THE STORY STARTS WITH / LUCIA LOCKED UP"), never invented timing or facts.
