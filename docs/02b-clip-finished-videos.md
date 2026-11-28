# 2b. Clipping finished streams and any video

You don't need a live stream. The same skill clips any **finished stream (VOD) or uploaded video** on YouTube, Twitch or Kick. The rest of the pipeline is the same from there (review → spec → `make_analysis.py` → post).

(`RUN` = the skill's `.venv` python + `scripts/run.py`.)

## 1. See what the video offers

```bash
RUN clipwatch info "<url>"
```

It prints the title, channel, live status, length, **whether there's a chat replay**, whether "Most replayed" data exists, and a `suggested_mode`: `vod`, `scan`, or `wait` (the stream only just ended and isn't processed yet).

## 2a. Finished stream with a chat replay: `vod`

```bash
RUN clipwatch vod "<url>" --top 10
```

- It reads the chat replay and finds spikes, counting each viewer once and ignoring links.
- If there are no clear spikes, it falls back to YouTube's **"Most replayed"** graph.
- It downloads **only the clip ranges**, not the whole stream, and writes clips plus frame sheets to a new folder (it prints `FOLDER: ...`).
- On busy chats lower the bar: `--factor 2 --min-msgs 8`.

## 2b. No chat replay (most uploaded videos, Twitch/Kick VODs): `scan`

```bash
RUN clipwatch scan "<url>"
```

It writes the full transcript (`transcript.txt`) and `signals.md` (loud moments, the "Most replayed" peaks). The agent reads them and **picks the moments by hand**, then cuts them:

```bash
RUN clipwatch cut --dir "<FOLDER>" --clips "1:12:30-1:13:10@25=gun test" "2:01:00-2:01:40@18=crash" --height 2160
```

- Format: `start-end@punch_second=label`. `@N` (optional) is the punch-in zoom second inside the clip, `=label` a short note.
- `cut` needs the folder `scan` made for that video (it reads `scan.json`).
- `--height 2160` cuts 4K when the VOD has it. A 4K source gives a much sharper facecam.

**Why scan, not vod, here:** one Kai Cenat VOD had no chat replay and no auto-captions. `vod` fell back to loudness and picked game noise and off-game moments, and 11 of 15 clips were dropped. The transcript scan with hand picks worked.

## 3. Known moments: skip detection entirely

If you already know where the moment is (a story beat, a timestamp someone posted), skip the review and go straight to a spec with a VOD range. Run `clipwatch scan "<url>"` once first: its folder is the spec's `folder`, and `make_analysis.py` cuts the range in 4K through it:

```jsonc
{"id": "gun_kai", "folder": "$CLIPS_DIR/<folder made by clipwatch scan>",
 "parts": [["3:19:20-3:24:10", 202.0, 214.0], ["3:19:20-3:24:10", 220.3, 234.5]],
 "hook": ["KAI FROZE", "WITH THE GUN IN GTA 6"], "vo": [[17.8, "He aimed at Tia instead."]]}
```

This is also how to build the **"same moment, different streamers" compilation**: cut each streamer's moment in their own scan folder, copy the pieces into one folder as `<id>_p0_cut.mp4`, `<id>_p1_cut.mp4`, …, and list them as parts.

## Tips

- **Right after a stream ends**, the VOD is throttled for a while (no 4K, ~30 KB/s). For a fast Short, cut from your live recording if you have one; otherwise wait. 4K appears hours later: `yt-dlp -F <url>` lists 2160p formats once they exist.
- **Members-only, age-restricted, Kick and sub-only Twitch VODs** need a browser login: add `--cookies chrome` (or `edge`/`firefox`/`brave`), only with the owner's agreement.
- Good finished-video clips are 15–60 s, starting 1–3 s before the setup and ending right after the payoff.
