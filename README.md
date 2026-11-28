# Snatchframe Shorts Agent

An AI agent (Claude Code) that runs a YouTube Shorts channel end to end:

- **watches** live streams,
- **cuts** the moments,
- **edits** them into 4K vertical Shorts with a voice-over,
- **posts** them to YouTube Studio,
- **reads** the channel's numbers and **rewrites** its own content strategy from them.

This is the exact setup behind [@snatchframeclips](https://www.youtube.com/@snatchframeclips), a GTA 6 stream-clip channel started on launch day (19 Nov 2026). Everything is here: the Claude skill, the pipeline scripts, the YouTube Studio automation, the content strategy and the data behind it, and every mistake and fix along the way.

> **Honest results so far.** In the first 5 days the channel posted 30 Shorts. **One** of them, "Kai Cenat Froze With the Gun in GTA 6", got 4,705 views, which is about 78% of all views. The next best got 205, and most got 4–60. The system works and the pipeline is solid. Finding the format that the Shorts feed pushes is still in progress, and [strategy/STRATEGY.md](strategy/STRATEGY.md) logs every check. Read it before you copy the format.

---

## What it does

```mermaid
flowchart TD
  A[Find streams<br/>clipwatch find / wait_live.sh] --> B[Record live<br/>keep_live.sh + clipwatch live]
  B --> C[Spot moments<br/>chat spikes + loudness]
  C --> D[Agent reviews<br/>frame sheets + transcript]
  D -->|keep| E[Spec JSON<br/>cold open, VO, callouts]
  D -->|drop| C
  E --> F[make_analysis.py<br/>cut, voice, pro_short render, QA]
  F --> G[Checks<br/>A/V sync, freezes, QA sheet]
  G --> H[Post<br/>Playwright to YouTube Studio]
  H --> I[Review numbers<br/>Studio views, feed share, stayed-to-watch]
  I --> J[strategy/STRATEGY.md<br/>rules updated]
  J --> D
```

| Stage | What runs | Where |
|---|---|---|
| Find | YouTube search + watchlist, live viewer and subscriber counts | `skills/gta-clip-studio` (`clipwatch find`), `pipeline/wait_live.sh` |
| Record | the live stream to disk, with auto-restart on drops | `pipeline/keep_live.sh` → `clipwatch live` |
| Detect | chat spikes (each viewer counted once) + loud moments → candidate clips | `clipwatch live` |
| Wake the agent | blocks until there are new clips, a low disk or the stream's end | `pipeline/watch_studio.py` |
| Review | frame sheet + transcript + chat per clip, keep or drop | `clipdesk pending / drop` |
| Edit | a spec → 4K 60 fps Short: cold open, captions, facecam panel, voice-over, callouts, SFX | `pipeline/make_analysis.py`, `segments.py`, `cutrec.sh`, `pro_short.py` |
| Thumbnail | frame + big text | `pipeline/thumb.py` |
| Post | upload, title, description, Public or schedule, wait for the copyright check, thumbnail | `studio/*.js` via Playwright MCP |
| Learn | view counts, feed share, retention → rules | [docs/05-review-loop.md](docs/05-review-loop.md), [strategy/](strategy/) |

## Quick start

1. **Install the skill.** Copy `skills/gta-clip-studio` to `~/.claude/skills/`, open Claude Code and say "set up GTA Clipping Studio". It installs Python 3.12, ffmpeg, yt-dlp, faster-whisper, Playwright, fonts and the sound kit, then checks everything. Details: [docs/01-setup.md](docs/01-setup.md).
2. **Install the pipeline extras** (the free voice and trend scout):
   ```bash
   python -m venv tools/.venv
   tools/.venv/Scripts/pip install -r requirements.txt   # Mac/Linux: tools/.venv/bin/pip
   ```
3. **Connect the posting browser.** Add the Playwright MCP server to Claude Code, open it once and sign in to YouTube yourself. Put your channel ID in `studio/*.js` ([docs/04-posting.md](docs/04-posting.md)).
4. **Open Claude Code in this folder.** The agent reads [AGENTS.md](AGENTS.md), its operating manual, and you can say:
   - "Find the biggest GTA 6 streams live right now and clip the best one."
   - "Clip the best moments from this finished stream / video: <url>." (YouTube, Twitch or Kick)
   - "Make a Short from this moment: <url> at 1:23:40."
   - "Review the channel's numbers and update the strategy."

## Repository map

```
AGENTS.md              the agent's operating manual: loop, rules, permissions, lessons (CLAUDE.md imports it)
skills/gta-clip-studio the Claude skill: find, record, detect, review, edit (pro_short), voices, setup
pipeline/              our layer on top: specs → Shorts, safe cutting, watchers, thumbnails, slots, trend scout
studio/                YouTube Studio automation (Playwright run-code scripts): upload, schedule, thumbnail, publish, delete
specs/examples/        real specs of posted Shorts, including the 4.7K-view one (k04_gun.json)
strategy/              STRATEGY.md (dated data log) + PLAYBOOK.md (current rules) + campaigns notes
docs/                  setup, live clipping, making Shorts, posting, review loop, campaigns, pitfalls
```

## Docs

1. [Setup](docs/01-setup.md): what to install, environment variables, disk space
2. [Live clipping](docs/02-live-clipping.md): picking streamers, recording, detection settings, batching, stopping cleanly
   - [Finished streams and any video](docs/02b-clip-finished-videos.md): chat replay spikes, "Most replayed", transcript scan, cutting exact ranges in 4K
3. [Making Shorts](docs/03-making-shorts.md): the spec format, cold opens, voice-over, callouts, SFX, QA and sync checks
4. [Posting](docs/04-posting.md): the YouTube Studio automation, scheduling, thumbnails, copyright checks, limits
5. [The review loop](docs/05-review-loop.md): how the agent reads the channel and rewrites the strategy
6. [Campaigns](docs/06-campaigns.md): paid clipping campaigns (contentrewards), which to join and which to skip
7. [Pitfalls](docs/07-pitfalls.md): every bug we hit, its cause and the fix

## Requirements

- Claude Code (desktop or CLI). Tested on Windows 11 with Git Bash. Mac/Linux paths are handled, but the setup is less tested there.
- An NVIDIA GPU is strongly recommended (NVENC encode + Whisper on CUDA). CPU works, just slowly.
- About 3 GB of disk per hour per recorded stream (1080p60). Clips go wherever `output_dir` points in the skill's `config.json`.
- A YouTube channel you own, signed in inside the Playwright browser. The agent never types passwords.

## Fair use and responsibility

This tool clips other people's streams.

- Always credit and link the streamer in the description. The posting scripts add a credit block.
- The YouTube originality update (Oct 2026) cuts reach for plain re-uploads, which is why this pipeline adds narration, cold opens and callouts. These help, but they don't guarantee fair use. You are responsible for what you upload.
- Don't upload anything YouTube's copyright check flags ("Publish anyway" is never used here). Licensed music (in-game radio, club songs, credits songs) gets Shorts blocked; see [docs/07-pitfalls.md](docs/07-pitfalls.md).

## Credits and licences

- Code: MIT ([LICENSE](LICENSE)).
- Built on yt-dlp, FFmpeg, faster-whisper (Whisper models), OpenCV + the YuNet face model, Playwright, edge-tts.
- Fonts in `skills/gta-clip-studio/assets/fonts`: Anton, Inter and Mukta (SIL Open Font License, licences included).
- The synthetic SFX (`whoosh`, `impact`, `pop`, `riser`, `stamp`, `whip`) are generated by `make_sfx.py`. The meme sounds the channel uses (`boom`, `bruh`, `wow`, `fahh`, `pipe`) are **not included**, because they are third-party clips. Add your own; see [skills/gta-clip-studio/assets/sfx/README.md](skills/gta-clip-studio/assets/sfx/README.md).
