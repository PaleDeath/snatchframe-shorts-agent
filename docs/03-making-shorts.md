# 3. Making Shorts

One spec file per Short → `pipeline/make_analysis.py` does the rest:
1. cut, then join the segments (with sync guards),
2. generate the narration voice (edge-tts, cached by text),
3. render through the skill's `pro_short` (Vice City Clean Reel style, facecam panel on top, word-by-word captions, punch-ins, SFX, -14 LUFS, 2160x3840 at 60 fps),
4. add optional callouts,
5. write a QA sheet.

```bash
tools/.venv/Scripts/python pipeline/make_analysis.py specs/k04_gun.json --stills-only   # QA sheet only, fast
tools/.venv/Scripts/python pipeline/make_analysis.py specs/k04_gun.json                 # full 4K render
```

## Why narration

YouTube's originality update (Oct 2026) cut reach for plain re-uploads at the channel level. Our first 26 Shorts were raw clips with captions, and they got **0%** traffic from the Shorts feed. The first narrated Short got feed views within 45 minutes. So every Short adds our own voice-over and framing.

Keep the VO short: 1–3 lines that say what the picture can't (the stakes, the choice, the twist), placed **between** the streamer's lines, never over the payoff.

## Spec reference

```jsonc
{
  "id": "k04_gun",                                   // output names: <id>_src.mp4, <id>_FINAL.mp4, <id>_QA.jpg
  "folder": "$CLIPS_DIR/2026-11-21_0649_Kai_Cenat_Live_<videoId>",   // the stream folder (env vars expand)

  // EITHER parts: pieces joined in order. "raw"/"rec" are labels only: each piece reads a pre-cut
  // file <id>_p<i>_cut.mp4 in the folder (make it with pipeline/cutrec.sh). A "h:mm:ss-h:mm:ss" label
  // instead makes make_analysis cut that VOD range in 4K itself.
  "parts": [["raw", 222.5, 225.0], ["raw", 201.5, 212.2], ["raw", 220.3, 234.5], ["rec", 0.5, 15.0]],
  // OR one VOD range + segments inside it:
  // "cut": "3:19:20-3:24:10", "segments": [[222.5, 225.0], [201.5, 234.5]],

  "hook": ["KAI CENAT FROZE", "WITH THE GUN IN GTA 6"],   // 2 short lines, big on frame 0, then a slim top bar
  "hook_until": 2.5,                                       // seconds the big hook stays
  "topic": "KAI CENAT · GTA 6 FINALE",                     // small tag above the hook
  "punches": [18.4],                                       // punch-in zoom (+ boom SFX) at these output seconds
  "vo": [[17.8, "He aimed at Tia instead."], [27.4, "The gun was empty anyway."]],   // [output sec, line]
  "vo_label": "",                                          // "" hides the VO speaker chip (campaigns that ban logos)
  "cap_fixes": [["HIM AND YAMO", "ANDIAMO"], ["FUCK", "F***"]],   // fix whisper mishearings, censor
  "cap_script": [[0.0, 0.7, "Exact line."]],               // optional: hand-timed captions instead of whisper
  "notes": [{"at": 13, "dur": 4, "text": "what's happening"}],    // shown only while nobody talks
  "sfx": [[12.3, "bruh", 0.5]],                            // meme sound on a moment: [sec, name, volume]
  "callouts": [[2940, 1200, 900, 600, [[9.8, 11.9]]]],     // enlarge small game UI: [x,y,w,h in 16:9 source px, windows]
  "cam": [0.0, 0.0, 0.288, 0.284],                         // lock the facecam box (fractions) if auto-detect grabs chat
  "crop_x": 0.5,                                           // horizontal centre of the 9:16 gameplay crop
  "layout": "stack"                                        // default; "full" = no facecam panel
}
```

Five real examples are in [specs/examples](../specs/examples):
- `k04_gun`: the 4.7K-view Short.
- `k05_help`: a choice with a callout.
- `k07_ending`.
- `m01_net`: a locked `cam`.
- `a08_list7`: a list format with callouts.

## Step by step

1. **Find the window.** Make a timing sheet from the file you'll actually cut, not from a preview download (a yt-dlp section preview was ~8 s off):
   ```bash
   ffmpeg -i piece.mp4 -vf "fps=1/2,scale=400:-1,drawtext=fontfile=Inter.ttf:text='%{eif\:t\:d}':fontsize=34:fontcolor=yellow:x=8:y=8,tile=7x10" -frames:v 1 sheet.jpg
   ```
   Use `fps=2` and a cropped box for 0.5 s precision on a reaction or a UI prompt.
2. **Cut pieces from a live recording only with `cutrec.sh`:**
   ```bash
   bash pipeline/cutrec.sh <rec.ts.mp4> <start_sec> <dur_sec> "$CLIPS_DIR/<folder>/<id>_p0_cut.mp4"
   ```
   It seeks 10 s early, then decodes forward to the exact frame. It **fails** on a bad A/V start or frozen frames. A plain `-ss X -i rec.ts.mp4` gave 0.4–4.5 s frozen openings (sparse keyframes). If it reports frozen frames, check where with `freezedetect`: a static cutscene hold or pause menu is real; keep your segments away from it.
3. **Cold open.** The first part is the peak (the gun up, the choice on screen, the crash), 2–3 s long. Then the setup, then the payoff. Never open on a calm establishing shot.
4. **QA:** `--stills-only`, then look at `<id>_QA.jpg`. Check that:
   - no caption or plate covers a face or the game's subtitles,
   - the facecam box holds only the face (lock `cam` if chat got in),
   - the hook is readable,
   - callouts sit where the UI is.
5. **Render**, then verify the final:
   ```bash
   ffprobe -v error -show_entries stream=codec_type,start_time,width,height,r_frame_rate -show_entries format=duration -of compact <id>_FINAL.mp4
   ffmpeg -hide_banner -i <id>_FINAL.mp4 -vf freezedetect=n=0.001:d=0.4 -an -f null - 2>&1 | grep -c freeze_start    # must be 0
   ```
   Video and audio must both start at `0.000000`, at 2160x3840, 60/1.

## Sync guards (why they exist)

A live auto-clip can start mid-GOP: the **video starts seconds after the audio** (one clip: 3.87 s). Cutting from 0 gave a frozen opening with audio 3.8 s early, on the most important Short of the night. `segments.py` now:
- reads both stream start times,
- **refuses any segment that starts before the first video frame**,
- fails if a cut piece's audio and video start more than 50 ms apart.

## Callouts

GTA 6 shows small UI that a 9:16 crop cuts off or shrinks to nothing: story **choices** (HELP / REFUSE, SAVE / LEAVE) sit at the far right, plus notifications and scan panels. Choices are the best-performing moment type, so always add a callout for them.
- Measure the box and its on-screen windows on a 0.5 s tile sheet of that box from `_src.mp4` (same timeline as the final); never guess.
- Callouts only work for UI that holds still. World-space labels (shop shelves) slide with the camera.

## Voice and SFX

- Voice: `en-US-AndrewMultilingualNeural` at +8% through edge-tts (free). "No audio received" means throttling, so the script waits 8 s between its 6 retries.
- Reel style plays a `boom` at 0:00 and on each punch-in. Other moments: `bruh` (a fail), `wow` (a flex), `fahh`, and `pipe` (sharp, use rarely). The meme sounds aren't in the repo; see `skills/gta-clip-studio/assets/sfx/README.md`. Missing files are skipped silently.
- The owner's feedback: the old synthetic whoosh at 0:00 "sounded sharp and annoying". Meme sounds replaced it.

## Thumbnails

```bash
python pipeline/thumb.py sheet <final.mp4> sheet.jpg                         # pick a frame with no burned captions
python pipeline/thumb.py make <final.mp4> 12.4 "KAI FROZE" "WITH THE GUN" thumb.jpg
```

It makes a 1080x1920 JPG under 2 MB in Anton. A solid band hides burned-in captions. Shorts accept custom thumbnails (docs/04).

## Music = blocked

In-game radio, club music, apartment speakers and the credits song all trigger Content ID, and Shorts get **blocked globally**. Before cutting:
- grep the transcript window for lyrics or station names.
- One whisper line spanning minutes means music is playing.
- People talking over a song hides it from the transcript: a Kai drone Short got claimed for a Gorillaz track under dialogue. If the upload says "Claimed content found" over most of the Short, drop it.
