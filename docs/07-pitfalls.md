# 7. Pitfalls: everything that broke, and the fix

One line per lesson: what happened → why → the fix. Agents add new ones at the bottom.

## Video and sync

- **Frozen opening + audio 3.8 s early** on a key Short (the owner caught it) → live auto-clips can start mid-GOP: video starts seconds after audio → `segments.py` refuses segments before the first video frame and fails on an A/V start mismatch. Check finals with `freezedetect` + stream `start_time`.
- **0.4–4.5 s frozen openings** cutting from `rec.ts.mp4` with a plain `-ss` → sparse keyframes ("Missing reference picture") → always cut with `pipeline/cutrec.sh` (10 s pre-roll seek + exact output seek; it fails on freezes or an A/V mismatch).
- **`cutrec.sh` says FROZEN FRAMES on a good piece** → static cutscene holds and pause menus are real freezes → check where (freezedetect timestamps) and keep segments away from them.
- **Segment timings ~8 s off** → they came from a yt-dlp `--download-sections` preview → time everything from the file you actually cut.
- **Blurry facecam** (the owner flagged low quality) → a 1080p source upscaled ~4x into the facecam panel, and 30 fps looked choppy → cut 4K sources (`clipwatch cut --height 2160`) when the VOD has them; render `out_size [2160, 3840]` at `fps 60`.
- **The facecam box included the chat overlay** → auto-detect grabbed the box around the cam + chat → measure the cam on a cropped frame and lock it with spec `"cam"`.
- **The QA sheet crashed with "Fontconfig error"** → the winget ffmpeg build has no fontconfig default → `drawtext` uses `fontfile=` with the bundled Inter font.
- **Captions covered the game's "WASTED"/"FAILED" banners and the VO caption** → hand-time `cap_script` around banners; tighten callout boxes.
- **VO captions split names whisper merged** ("Kai Cenat") → `pro_short` uses the script's spelling for VO lines.

## Live recording

- **The recorder dropped twice in 15 min** with the stream still live → `keep_live.sh` restarts it while `/live` reports the same URL.
- **The recording silently stopped** → the streamer ended and restarted under a **new URL** → `keep_live.sh` exits `NOT_LIVE <new url>`; start a new recorder on it.
- **One stream kept recording 2 hours after "stopping" it** (6.4 GB) → `TaskStop` killed only the outer shell; the bash loop restarted clipwatch → kill the `keep_live` bash PIDs **and** the clipwatch trees, then re-list after 30 s.
- **Orphan yt-dlp/ffmpeg after killing a live run** → children outlive the parent → `taskkill /T` on the parent PID. Never kill `ffmpeg.exe` by name; other tools use it too.
- **Zero clips in 1h43m** on a huge chat → chat-only spikes never stood out → `--source both --factor 1.7 --min-msgs 6 --loud-db 8`.
- **The watcher woke every 2 min on filler** on busy chats → the spike ratio is relative to the first minute → `watch_studio.py <glob> 4` batches (4 clips or 15 min).
- **The 4.7K-view gun scene was auto-dropped** as a weak spike (x2.0–x3.8) → known story beats don't always spike chat → cut known beats from `rec.ts.mp4` by time.
- **The recording froze at a fixed frame count** with the process still alive → the streamer had ended the stream → check `/live` when `rec.ts.mp4` stops growing.
- **The VOD crawled at ~30 KB/s right after the stream** → post-live HLS is throttled for a while → cut fast Shorts from the live recording instead.
- **Recording time ≠ VOD time** → reconnects drop minutes → correlate audio envelopes near each moment; the offset changes after each reconnect.
- **faster-whisper segfaulted (exit 139)** → the skill venv was built on Anaconda Python 3.10 → build it with a clean CPython 3.12.
- **Whisper on the GPU failed (cublas missing)** → CUDA libs not on PATH → CPU `small` model as a fallback.
- **The disk filled mid-stream** → about 3 GB/h per stream (1080p60) → `LOW_DISK` exit under 10 GB; delete finished recordings right after posting.

## Content and copyright

- **Shorts blocked globally** → in-game radio (a Weeknd song on a plane), apartment speakers (a Gorillaz track under dialogue), credits songs → skip music windows: a whisper line spanning minutes = music; grep transcripts for lyrics and station names. Never "Publish anyway".
- **Claimed for music under talking** → the transcript check misses songs people talk over → if a claim covers most of the Short, drop it.
- **A clip of the streamer watching someone else's upload** → not their gameplay, and the credits song gets claimed → drop.
- **"The ending" wasn't the ending** → an arrest scene looked final, but the story went on 30+ min → wait for STORY COMPLETE / the credits before titling anything "ending".
- **Story choices cut out of the frame** → GTA 6 draws HELP/REFUSE and SAVE/LEAVE at the far right → always add a callout.
- **Callouts missed the UI** → world-space labels move with the camera → callouts only for screen-fixed UI (notifications, choices, scan panels).
- **Raw clips got 0% Shorts-feed traffic** (26 Shorts) → YouTube's Oct 2026 originality update → narration + cold opens + our framing on every Short.
- **The synthetic whoosh at 0:00 annoyed the owner** → it was sharp → meme SFX (`boom` at 0:00 and on punches).

## YouTube Studio

- **An edit landed on the wrong video** → Studio SPA kept the previous editor after `goto` → `about:blank` → `goto` → `reload`, and verify the Short ID on the page first.
- **Fill script typed into the wrong title box** → the upload dialog opened on top of an edit page → scope selectors to `ytcp-uploads-dialog`.
- **A custom thumbnail vanished** → it's not auto-saved → `save_thumb.js` after the upload.
- **Uploads stopped at 10/day** → the new-channel daily limit; phone verification doesn't lift it → the owner unlocks the Advanced feature; queue finals meanwhile.
- **Draft delete button not found** → drafts say "Delete draft video" → tick the checkbox, then that button.
- **A generated fill script threw a SyntaxError** → `\n` from a `sed` replacement became real newlines inside a JS string → build with `mk.py` or join lines with `String.fromCharCode(10)`.
- **The upload dialog said "Daily upload limit" / clicks failed** → the red bar at the bottom blocks the form → detect `text=Daily upload limit` first and stop.
- **The playwright browser froze for hours** → three calls hit 30-min timeouts → keep runs short with explicit waits, and ask the owner to close a stuck window. Don't kill browsers by name.

## Process

- **Watchers started with `&` never woke the agent** → only harness background tasks notify → use `run_in_background`.
- **Three days without a post** → the feed only tests what's uploaded → keep volume up while you test formats.
- **A "winning rule" from one Short failed on the next two** → one hit is an anecdote → log the test and compare at the same age before you promote a rule (docs/05).
