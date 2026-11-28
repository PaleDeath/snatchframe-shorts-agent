# 1. Setup

## The skill (does the heavy lifting)

```bash
cp -r skills/gta-clip-studio ~/.claude/skills/        # Windows: C:\Users\<you>\.claude\skills\
```

Then, in Claude Code, say **"set up GTA Clipping Studio"**. The skill's `SKILL.md` section 0 runs the installer:
- **Windows:** `setup/install.ps1`
- **Mac/Linux:** `setup/install.sh`

It installs Python 3.12, ffmpeg (full build), Node.js, yt-dlp, faster-whisper, OpenCV, Playwright plus headless Chromium, and the fonts. It ends with `setup/setup.py --check`, which must print `READY`.

It picks your hardware itself:
- **NVIDIA:** NVENC + Whisper `large-v3-turbo` on CUDA.
- **Mac:** VideoToolbox.
- **Anything else:** CPU.

Its settings are in `config.json` (created from `config.example.json`). Set:
- `output_dir`: where recordings and clips go. Put it on a big drive.
- `edit_style: "reel"`, `cam_mode: "facecam"`, `voice_mode: "game"`: what this channel uses.

> **Known trap (Windows):** if the first `python` on PATH is Anaconda, the installer builds `.venv` on it and faster-whisper segfaults on model load (exit 139). Build the venv with a clean CPython 3.12 instead: `<cpython-3.12>/python.exe setup/setup.py`.

## The pipeline extras

```bash
python -m venv tools/.venv
tools/.venv/Scripts/pip install -r requirements.txt      # Mac/Linux: tools/.venv/bin/pip
```

- `edge-tts`: the free narration voice (`en-US-AndrewMultilingualNeural`, +8% rate) used by `make_analysis.py`.
- `playwright`: for `trend_scout.py`, which drives your installed Chrome headless.

## Environment variables

| Variable | Default | Used by |
|---|---|---|
| `FFMPEG_DIR` | the folder of `ffmpeg` on PATH | every pipeline script. Set it when the full ffmpeg build isn't on PATH (e.g. winget installs it under `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg...\bin`). |
| `CLIP_SKILL` | `~/.claude/skills/gta-clip-studio` | `make_analysis.py`, `watch_studio.py`, `keep_live.sh`, `wait_live.sh`, `thumb.py` |
| `CLIPS_DIR` | none (specs use `$CLIPS_DIR/...`) | spec `folder` paths |
| `CHANNEL_NAME` | `us` | the "Subscribe to …" line in descriptions (`studio/mk.py`) |
| `CALLOUT_ENC` | `-c:v h264_nvenc -preset p5 -cq 18 -b:v 0` | the callout overlay encode. Use `-c:v libx264 -crf 16` without NVIDIA. |

## Browser for posting

Add the **Playwright MCP** server to Claude Code. Open its browser once and sign in to the YouTube account that owns the channel; that's the only manual login. Then set `CHANNEL` (your `UC...` id) at the top of each `studio/*.js` that has it:

```bash
sed -i "s/YOUR_CHANNEL_ID/UCxxxxxxxxxxxxxxxxxxxxxx/" studio/*.js
```

Playwright MCP only uploads files from inside its workspace folder. Copy finals into a folder under this repo (e.g. `READY_TO_POST/`, gitignored) before uploading.

## Keeping the PC awake

A long live session needs the PC awake without changing power settings. Run this in the background:

```bash
python -c "import ctypes,time; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); time.sleep(36000)"
```

That holds Windows awake for 10 hours.

## Disk

- About 3 GB per hour per stream at 1080p60. Two streams for a night is about 40 GB.
- `watch_studio.py` exits with `LOW_DISK` under 10 GB on the clips drive or on C: (renders and temp files land there).
- Delete recordings as soon as you're done with a stream (docs/02).
