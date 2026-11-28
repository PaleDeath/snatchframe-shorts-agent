# 2. Live clipping

## Pick streamers

```bash
RUN clipwatch find --topic "GTA 6" --keywords "gta 6,gta vi,gta6" --live --english
```

(`RUN` = the skill's `.venv` python + `scripts/run.py`.) The list shows URLs, not channel names, so check each one:

```bash
yt-dlp --skip-download --print "%(concurrent_view_count)s viewers | %(channel_follower_count)s subs | %(channel)s | %(uploader_id)s" <url>
```

**What we learned picking streamers (launch week):**
- **Prefer big English-speaking names with a big, reactive facecam** over raw viewer counts. Some streams with the most viewers were non-US channels whose names mean little in the Shorts feed.
- **Prefer streamers who are still in the story.** Story beats (choices, betrayals, the ending) gave every Short that worked. Free roam after the story gave about 30 clips and 1 usable Short in an evening.
- **A tiny facecam is a dealbreaker.** The facecam panel is upscaled to the top 38% of the Short.
- **Big streamers play the same story beats hours apart.** When one hits a beat that did well, wait for the others to reach it (see the playbook's contrast and compilation idea).

Wait for a streamer to go live (exits on the first one):

```bash
bash pipeline/wait_live.sh KaiCenatLive kaicenat IShowSpeed FanumLive     # background task
```

## Record

```bash
bash pipeline/keep_live.sh "https://www.youtube.com/watch?v=<id>" "https://www.youtube.com/@<handle>/live"   # background task
```

- It runs `clipwatch live <url> --source both --factor 1.7 --min-msgs 6 --loud-db 8`. That is chat spikes **and** loudness: chat-only spikes found nothing in 1h43m on a huge chat.
- It checks the channel's `/live` page between runs and restarts the recorder if the stream is still live under the **same** URL. Speed's finale dropped twice in 15 minutes.
- It exits with `NOT_LIVE` when the stream ends **or the streamer restarts under a new URL**. Check `/live` again and start a new recorder for the new URL.
- Output: `<output_dir>/<date>_<channel>_<videoId>/` holding `rec.ts.mp4`, `rec.log`, `chat.log`, `clips.json`, `NN_hhmmss.mp4` clips plus `.srt`, and `review/NN_sheet.jpg`.

## Get woken up

```bash
python pipeline/watch_studio.py "<output_dir>/*_<Channel>_<videoId>" 4     # background task
```

- A **glob** follows the newest folder (keep_live restarts make new folders).
- The `4` batches: wake after 4 new clips **or** 15 minutes. The clip ratio is measured against the first minute's chat, so busy chats read x9–17 all the time and fire every 2 minutes on filler.
- Chat spikes under x4 are auto-dropped. Known story beats can come in at x2–x4 (the 4.7K-view gun scene did!), so **cut known beats by time from `rec.ts.mp4`**; don't wait for a spike.
- It exits with `NEW_CLIPS`, `LOW_DISK` or (single-folder mode) `STUDIO_DONE`. Restart it after every review.

## Review

```bash
RUN clipdesk pending --dir <folder>      # transcript + chat + frame sheet per clip
RUN clipdesk drop 12 --dir <folder> --note "menu / shopping / no reaction"
```

Read the frame sheet image. Typical drops:
- NO SIGNAL / capture-card screens, the stream starting, menus, settings, maps.
- The streamer **off camera**: their "no no no" is about real life, not the game.
- The streamer watching someone else's video (for example a credits upload, which also means a copyright claim).
- Calm shopping, driving, money talk, cutscene dialogue with no reaction.

The transcript misleads: big reactions in text are often off-game. Trust the frames.

## Stop a stream cleanly

1. `TaskStop` the background task. **This only kills the outer shell.** The `while` loop in `keep_live.sh` survives and starts a new recorder: one stream kept recording unseen for 2 hours (6.4 GB).
2. Kill the loop and the recorder trees by PID. On Windows:
   ```powershell
   Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'keep_live|clipwatch live' } | Select ProcessId, CommandLine
   taskkill /PID <pid> /T /F
   ```
3. List them again 30 seconds later. Nothing may come back.
4. Delete the recording videos (`*.mp4`) and keep the text files (`.srt`, `clips.json`, `chat.log`) for notes.

**Never kill by process name.** Other tools run identical `ffmpeg.exe` processes.

## After a stream ends

- For about the first hour, the VOD is served from a throttled post-live HLS (~30 KB/s, no 4K, no duration). Cut fast Shorts straight from `rec.ts.mp4` (1080p60) instead.
- Hours later the VOD offers 2160p: `clipwatch cut --height 2160` for 4K sources (sharper facecam).
- The live recording loses minutes to reconnects, so **recording time ≠ VOD time**. To map one to the other, correlate 100 Hz audio envelopes near each moment (60 s of the recording against the VOD audio, numpy FFT). The offset drifts after every reconnect.
