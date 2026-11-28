# GTA Clipping Studio

Paste a YouTube, Twitch or Kick link → get finished, ready-to-post 9:16 Shorts. A skill for **Claude Code**.

- Works on **live streams** (clips while the stream is still running), **finished streams** and **any video**
- **YouTube, Twitch and Kick**: Twitch chat is read live, Kick lives are clipped where the stream gets loud
- **Finds streams for you**: "find today's biggest GTA 6 streams" searches YouTube by views and checks your
  watchlist of creators (YouTube, Twitch, Kick)
- Finds the best moments by itself: chat spikes, YouTube "Most replayed", loud reactions and the transcript
- **Facecam or faceless, you pick:** with facecam = the streamer's face cam in a panel on top and the gameplay below
  (found automatically); faceless = only the gameplay, the face cam is cropped away or blurred
- **POSTING.md**: a ready caption and hashtags for every Short, to paste when you post
- **Two editing styles, you pick:**
  - **GTA 6 Neon Style** - our case-file look: hook plates, case counter, CONFIRMED/RUMOR stamps, word-by-word
    captions, neon borders, punch-ins, SFX
  - **Vice City Clean Reel** - a clean, professional reel: hook on top, the game's dialogue as captions at the bottom,
    soft motion, no stamps
  - both: -14 LUFS sound, up to 4K 60 fps
- **Three sound options, asked every time you paste a link:**
  1. **In-game sound only** - the game's own dialogue, sound and music; captions follow the game's subtitles
  2. **In-game sound + our voice-over** - a male and a female generated voice talk about the scene (you approve the script first)
  3. **In-game sound + your own voice** - Claude writes the script, you record it, it goes on top
- Fast on NVIDIA GPUs, and it still works on any PC (CPU fallback)

## What you need

- **Claude Code** (desktop app or terminal) on Windows 10/11, macOS or Linux. It runs on your own PC, not in the
  claude.ai web chat.
- About 6 GB of free disk space, and internet for the first setup.
- Optional: an NVIDIA GPU (much faster); an ElevenLabs account and API key (only for the voice-over option).

## Install (2 minutes of your time; setup runs by itself)

1. Unzip `gta-clip-studio.zip`.
2. Open Claude Code and paste the text from **`INSTALL_PROMPT.txt`** (replace the path with where you unzipped it).
3. Claude copies the skill into place, tells you what it will install, and on your OK installs everything:
   Python, ffmpeg, Node.js, yt-dlp, faster-whisper, Playwright, fonts and sound effects. It ends with `READY`.

Manual install instead: copy the `gta-clip-studio` folder to `~/.claude/skills/` (Windows:
`C:\Users\<you>\.claude\skills\`), then run `setup\install.ps1` (Windows) or `bash setup/install.sh` (Mac/Linux).

## Use

Just talk to Claude:

> Make 5 shorts from this: https://www.youtube.com/watch?v=...

> This stream is live, clip it: https://www.youtube.com/@channel/live

> Find today's biggest GTA 6 streams and show me the top 5

Put the creators you clip for in `~/GTA-Clip-Studio/watchlist.txt`, one per line: `youtube:@handle`,
`twitch:<login>` or `kick:<name>`.

The first time, Claude installs everything it needs. Then, for every link, it asks: **which of the three sound
options**, then **which editing style** (GTA 6 Neon Style or Vice City Clean Reel), then **with facecam or
faceless**, and **how many clips**. Then it cuts, edits in the Case File style, checks every Short, ranks them and
gives you the files. Finished shorts are in `~/GTA-Clip-Studio/clips/<date>_<channel>_<id>/final/`, and
`BEST.md` there lists them best first, and `POSTING.md` has the caption and hashtags for each.

## Our voice-over (option 2, needs an ElevenLabs key)

1. Create the file `.env` in the skill folder (`~/.claude/skills/gta-clip-studio/.env`) with one line:
   `ELEVENLABS_API_KEY=your_key_here`
   Keep this key private: don't paste it into a chat or share the folder with it inside.
2. Pick option 2. Claude lists your voices and you pick the male voice (A) and the female voice (B).
3. Claude writes the script for each clip, shows it to you, and generates the voices only after your OK.
4. Make an option your default if you like (`voice_mode` in `config.json`: `game`, `game_vo` or `own`).

## No PC? Clip from your phone (free)

This skill needs a PC with Claude Code. No PC or no Claude plan? Use **Opus Clip** on your phone, free:

1. Open https://www.opus.pro or install the **OpusClip** app (Play Store / App Store) and sign up free.
2. Paste the YouTube link and tap **Get clips**. Its AI picks the best moments and makes 9:16 clips with captions.
3. Pick the clips you like, then download or post them to Shorts, Reels or TikTok.

The free plan gives monthly credits (check the current limits on their site). Live-stream clipping, chat spikes and
your own voice-over need this skill on a PC.

## Settings (`config.json`, made by setup)

| Key | Meaning |
|---|---|
| `output_dir` | where clips go |
| `voice_mode` | `game` (default), `game_vo` or `own` |
| `edit_style` | `neon` (GTA 6 Neon Style, default) or `reel` (Vice City Clean Reel) |
| `cam_mode` | `facecam` (cam panel on top, default) or `faceless` (gameplay only, cam hidden) |
| `elevenlabs.voices` | your voices: `voice_id`, `label`, caption `color` |
| `caption_lang` | `en`, `hi`, … or `auto` |
| `hashtags` | default hashtags in POSTING.md when a Short has none of its own |
| `find_english_only` | `true` = `find` skips titles in other scripts (Hindi, Arabic, …) |
| `watchlist` | path of your watchlist (default `~/GTA-Clip-Studio/watchlist.txt`) |
| `encoder`, `whisper_device`, `whisper_model` | picked by setup for your PC |

## Fair use

Always credit and link the original streamer in the post description (`POSTING.md`, `CREDITS.txt`); nothing is written on the Short itself. Reposting
someone else's content needs their permission or must count as fair use. Commentary voice-over and edits help, but
you are responsible for what you upload.

## Troubleshooting

- Check the install: ask Claude "check GTA Clipping Studio setup", or run `.venv` python with `setup/setup.py --check`.
- YouTube errors: update yt-dlp with `.venv` python `-m pip install -U "yt-dlp[default]"`.
- Members-only or age-restricted videos, Kick and sub-only Twitch VODs need your browser's login cookies. Ask Claude.

Built on open-source tools: yt-dlp, faster-whisper (OpenAI Whisper models), FFmpeg, OpenCV (YuNet face model),
Playwright, and the Anton and
Inter fonts (SIL Open Font License, licences in `assets/fonts`).
