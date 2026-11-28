---
name: gta-clip-studio
description: Turn any YouTube, Twitch or Kick live stream, finished stream or video (GTA 6 and other gaming) into ready-to-post 9:16 Shorts automatically, and find the biggest streams to clip for a topic (YouTube search + a watchlist of creators). It installs everything it needs first, then asks the sound (in-game sound only, in-game sound + our male/female generated voice-over, or in-game sound + your own voice) and then the editing style (GTA 6 Neon Style - the case-file look with plates, counter, stamps and neon borders - or Vice City Clean Reel - a clean professional reel with a hook on top and the game's dialogue as captions), then facecam or faceless (the streamer's face cam in a panel on top with the gameplay below, or gameplay only with the face cam cropped away or blurred), finds the best moments (chat spikes, "Most replayed", loudness, transcript), cuts and edits them up to 4K 60 fps, and writes a POSTING.md with a caption and hashtags per Short. Use it whenever the user pastes a YouTube, Twitch or Kick link (live, finished live or video) and asks for clips, shorts, reels or highlights ("clip this stream", "make 5 shorts from this", "is live ki clipping karo", "isme se clips banao"), asks which streams to clip ("find today's biggest GTA 6 streams", "koi badi stream dhundo"), or asks to set up or install GTA Clipping Studio.
---

# GTA Clipping Studio

Paste a YouTube link, get finished Shorts in one of two house styles: **GTA 6 Neon Style** or **Vice City Clean Reel**.
Everything runs on the user's own PC.

`SKILL` below = the folder this file is in. Run every tool through the skill's own Python:

- Windows: `"SKILL/.venv/Scripts/python.exe" "SKILL/scripts/run.py" <tool> ...`
- Mac/Linux: `"SKILL/.venv/bin/python" "SKILL/scripts/run.py" <tool> ...`

Below, `RUN <tool> ...` means that command. The tools are `clipwatch` (find and cut), `clipdesk` (review, drop, rank),
`voice` (generated voices) and `pro_short` (the Shorts editor, both styles).

## The order is always the same

1. **Install first** (section 0). The first time the skill is added to Claude, and whenever something is missing,
   install all the software before anything else, even if the user already pasted a link.
2. **Then the link.** No link yet, or the user asks what to clip? Find streams first (section 1a). When the user gives
   a link (YouTube, Twitch or Kick: live, finished live or any video), ask, in this order: the **sound**
   (3 options), then the **editing style** (2 options), then **facecam or faceless** (2 options), then how many clips
   (section 1). Nothing gets cut or edited before the user picks.
3. **Then cut, edit in the chosen style, QA, rank and report** (sections 2-6).

## 0. Install (automatic, always first)

If `SKILL/.installed` doesn't exist, or a tool fails with a missing module or command, set the skill up first:

1. Tell the user in one short message what will be installed and ask for an OK: Python 3.12, ffmpeg (full build) and
   Node.js if missing (winget on Windows, Homebrew or apt on Mac/Linux), then yt-dlp, faster-whisper,
   OpenCV + a 0.2 MB face model (finds the facecam), Playwright + headless Chromium, free fonts (Anton, Inter) and
   the sound-effect kit, all inside the skill
   folder. The whisper model downloads once (about 0.5-1.6 GB).
2. On their OK, run it in the background (5-20 min):
   - Windows: `powershell -ExecutionPolicy Bypass -File "SKILL/setup/install.ps1"`
   - Mac/Linux: `bash "SKILL/setup/install.sh"`
3. When it finishes, run the check: `"SKILL/.venv/.../python" "SKILL/setup/setup.py" --check`. It must end with
   `READY`. If something is missing, fix that one thing and check again.
4. Then say in two lines: "Ready. Paste a YouTube, Twitch or Kick link (live, finished live or video), or ask me to
   find today's biggest streams for a game."

Setup picks the hardware by itself: NVIDIA = NVENC + whisper large-v3-turbo on the GPU, Mac = VideoToolbox, any other
PC = CPU (slower but works).

## 1a. No link yet: find streams to clip

`RUN clipwatch find --topic "GTA 6" --keywords "gta 6,gta vi,gta6"` lists the best streams to clip, live ones first,
then by views. It checks two places:

- **YouTube search**: the most viewed long streams/videos for the topic in the window (`--when hour/today/week/month`,
  default today), or only what is live right now (`--live`).
- **The watchlist** (`~/GTA-Clip-Studio/watchlist.txt`, made on the first run): one creator per line,
  `youtube:@handle`, `twitch:<login>` or `kick:<name>`, optionally `| topic`. For each it takes the live stream if
  there is one, else the newest matching VOD. Help the user fill it with the creators they clip for.

`--keywords` = the spellings people really put in titles (only titles with one of them count). `--english` skips
titles and channels written in other scripts (Hindi, Arabic, ...). `--search "words"` = an exact YouTube search.
It prints each result with its `mode` and URL and saves the list (`LIST: ...`). Show the user the top 5 in a short
list and let them pick; then continue with section 1 for the picked URL. Never clip without the user's pick.

## 1. When the user gives a link: sound, style, facecam

1. Run `RUN clipwatch info "<url>"`. It prints title, channel, `live_status`, length, chat replay yes/no and
   `suggested_mode` (`live` / `vod` / `scan`).
2. Ask **in one AskUserQuestion call**, before cutting anything, the questions in this order:
   - **Question 1 - Sound / voice** (exactly these three):
     1. **In-game sound only (Recommended)** - the game's own dialogue, sound and music stay exactly as they play. No
        generated voice. Captions follow the game's dialogue; the edit follows what the game shows and tells.
     2. **In-game sound + our voice-over** - the game sound stays, and our two generated characters (one male, one
        female) talk over it about what the scene shows. You write the script first and show it for approval.
     3. **In-game sound + my own voice** - the game sound stays, and the user's own recorded voice goes on top. You
        write the script first; the user records it.
   - **Question 2 - Editing style** (exactly these two):
     1. **GTA 6 Neon Style (Recommended)** - our case-file look: big hook plates, a case counter (`FILE 02/05`), claim
        plates, `CONFIRMED` / `RUMOR` / `THEORY` stamps only where there is a claim, word-by-word captions, neon borders,
        punch-ins with a flash, SFX. Bold and loud, made for GTA 6 news, reveals and story moments.
     2. **Vice City Clean Reel** - a clean, professional reel: the gameplay plays as it is, a short hook line on top
        (it opens big, then settles into a slim top bar) with a small topic tag, the game's dialogue as clean captions at
        the bottom, a short "what's happening" line when nobody talks, smooth punch-ins and soft text animation.
        No stamps, no counters, no neon. Made for calm story scenes and cinematic gameplay.
   - **Question 3 - Facecam** (exactly these two):
     1. **With facecam (Recommended)** - when the streamer has a face cam, the Short shows it in a panel on top and the
        gameplay below, so viewers see the reaction. Clips without a face cam stay full-screen gameplay.
     2. **Faceless (no facecam)** - only the gameplay, full screen. The streamer's face cam never shows: the crop moves
        away from it, or it is blurred out when the crop can't avoid it. Good for pure gameplay / story channels.
   - **Question 4 - How many clips**: 3 / 5 / 10 (or Other). For a live stream: "as many as happen" / a number.
   `config.json` holds the user's usual picks (`voice_mode`: `game` / `game_vo` / `own`; `edit_style`: `neon` / `reel`;
   `cam_mode`: `facecam` / `faceless`); list those first. If the user already answered one in their message, don't ask
   it again.
3. Option 2 needs the voices: run `RUN voice status`.
   - Key missing: the user adds `ELEVENLABS_API_KEY=...` to `SKILL/.env` themselves (or sets that environment
     variable). Never ask them to paste the key into the chat, and never print it.
   - Voices not set: `RUN voice voices`, show the list, ask which is the **male** voice (`a`) and which the **female**
     voice (`b`), then `RUN voice set a <voice_id> --label "Name"` and the same for `b`.
   - One test line: `RUN voice say a "Quick test." --out "<output>/voice_test.mp3"`.
4. Option 3: tell the user they will get a script per clip and record it, one file per line (wav/mp3, phone recording
   is fine), named `NN_line1.wav`, `NN_line2.wav` ... in `<FOLDER>/my_voice/`.

## 2. Find and cut the moments

`N` = the number of clips asked for.

| Link | Command | What happens |
|---|---|---|
| finished stream with chat replay (`vod`) | `RUN clipwatch vod "<url>" --top N` | chat spikes (each viewer counts once, links ignored), falls back to "Most replayed"; downloads only the clip parts |
| any other video (`scan`) | `RUN clipwatch scan "<url>"`, you pick, then `RUN clipwatch cut --dir "<FOLDER>" --clips ...` | see below |
| live or upcoming (`live`) | `RUN clipwatch live "<url>"` in the background (`--top N` if a number was given) | records, reads chat, cuts while it runs; section 5 |

**Twitch and Kick** work the same way (`info` says `platform`):
- Live: YouTube and Twitch chat is read (Twitch anonymously, no login). Kick chat can't be read, so a Kick live is
  clipped where the sound gets loud (shouting, laughing, big action; `--loud-db 9` = how much louder). If a YouTube or
  Twitch chat stays empty for 5 min, loudness is added by itself. Force it with `--source loud` or `--source both`.
- Finished Twitch/Kick streams have no chat replay here: `info` suggests `scan` (you pick from the transcript). `vod`
  also works: it falls back to loud moments.
- Kick (and sub-only Twitch VODs) often need the browser login: add `--cookies chrome` (or edge/firefox/brave), only
  if the user agrees.

**Scan route:** read `transcript.txt` and `signals.md`. Pick the N best self-contained moments (a funny line, a fail,
a clutch play, rage, a story reveal, a new game feature). Cut N + 1-2 extras. 15-60 s each, start 1-3 s before the
setup, end right after the payoff:
`RUN clipwatch cut --dir "<FOLDER>" --clips "12:30-13:10@25=helmet fail" "1:02:00-1:02:40@18=clutch"`

**Chat spike settings (learned on real launch streams):** the default `--factor 3` misses moments on big streams whose
chat is busy all the time (steady 8-12 viewers per 10 s; the biggest jumps were x2.2-2.7). If a live run has no clips
after 10-15 min of real gameplay, restart it with `--factor 2 --min-msgs 8` (small chats: `--factor 2.5 --min-msgs 3`).
A countdown or waiting screen before a launch has no real moments: expect no clips there, and drop any it makes.

Other options: `--lang auto` for non-English speech, `--length 60` for longer clips. Every route prints `FOLDER: ...`.

## 3. Review each clip

`RUN clipdesk pending --dir "<FOLDER>"` prints, per new clip, the chat at the spike, the transcript with seconds and a
frame sheet. **Look at the frame sheet** with Read, read the transcript and chat, and work out what really happened.

- **Drop** when nothing happened: countdown/waiting screens, menus, settings, loading, map browsing with no reveal,
  walking around with no speech, giveaway/"hi from X" chat waves, raids, spam.
  `RUN clipdesk drop N --dir "<FOLDER>" --note "why"`
- **Keep** a real moment (story scene, reveal, new feature, fail, funny line, reaction) and edit it (section 4).

**The game's on-screen subtitles are the source of truth for wording.** Whisper mishears game dialogue (real
examples: "They're late" heard as "That lady", "Let's find a side way in" as "sideway and why"). Read the subtitle on
the frames and fix the words (`cap_fixes` or `cap_script`, section 4).

## 4. Edit every kept clip in the chosen style

Both styles share: full-screen 9:16 crop (no blurred borders), the hook readable on frame 0, word-by-word captions of
the game's dialogue (current word yellow), punch-ins, the SFX kit and a -14 LUFS mix. All on-screen
text in English. Details and every field: `SKILL/reference/PRO_SHORTS.md`.

- **GTA 6 Neon Style** (`"style": "neon"`, default): hook plates, a case counter (`"counter": ["FILE", "03", "05"]`),
  claim plates that pop in (`"claims"`), a `CONFIRMED` / `RUMOR` / `THEORY` / `BUSTED` stamp **only where there is a
  claim** (and only what the clip shows or an official source confirms), neon borders, a white flash on punch-ins,
  a follow card at the end.
- **Vice City Clean Reel** (`"style": "reel"`): one hook line (`"hook"`) that opens big and settles into a slim top bar,
  a small `"topic"` tag above it (`"GTA 6 · PROLOGUE"`), the dialogue captions at the bottom, and `"notes"` -
  short "what's happening" lines for moments when nobody talks (`[{"at": 13, "dur": 4, "text": "Lucia watches the
  yard from her cell"}]`, shown only while no caption is on screen). No counter, no claims, no stamps, no neon; softer SFX.
  Keep the gameplay plain - one punch-in on the key moment is enough.

1. Write `<FOLDER>/shorts.json` with one entry per kept clip. Use the raw clip as the source:
   `"source": "<FOLDER>/<clip file>.mp4"` per short, `start`/`end` inside that clip. For a live recording keep the
   whole height: `"crop_rows": [0, 1.0]`.
   **Facecam, by the user's pick (Question 3):** set the top-level `"layout"` in shorts.json (or per short):
   - **With facecam** → `"layout": "stack"`: the face goes in a panel on top (`"cam_share": 0.38` of the height) and
     the gameplay below, with every plate moved under the panel.
   - **Faceless** → `"layout": "faceless"`: full-screen gameplay; the crop slides off the face cam (logged
     `faceless: crop_x ... -> ...`), or the cam is blurred when a pan can't avoid it. Check the QA sheet: no face may
     show anywhere.
   Both find the cam box by themselves (logged as `"cam": [x, y, w, h]`); check the QA sheet and copy that `"cam"` into
   shorts.json to lock it, or fix it by hand. `RUN facecam "<clip>" --sheet check.jpg` finds it on its own and draws the
   box. A clip with no face cam (pure gameplay, cutscene) is a plain full-screen crop in both cases; say so in the
   report when the user picked "with facecam" but the stream has none.
2. Sound, by the option the user picked:
   - **Option 1 - in-game sound only:** no `vo`. Captions from the game dialogue. Fix wording with
     `"cap_fixes": [["THAT LADY", "THEY'RE LATE"]]`, or give the exact lines with
     `"cap_script": [[0.0, 0.7, "Let's find a side way in."], [1.0, 2.8, "And why're we doing either of those things?"]]`.
     Swear words in the game stay in the audio; write them with asterisks in captions (`F***ING`).
   - **Option 2 - game sound + our voice-over:** first write the script for each clip, about what the scene shows
     (who, where, what happens, what's new in the game), timed to the clip: one line about every 3-6 s, 6-14 words,
     male `a` and female `b` taking turns like a duo, never talking over the payoff or a key game line, no swearing,
     nothing invented. **Show the scripts to the user and wait for OK**, then add them as
     `"vo": [[0.3, "a", "line"], [4.5, "b", "line"]]`. The game ducks under the voices and comes back in the gaps.
   - **Option 3 - game sound + your own voice:** write the script the same way, show it, and ask the user to record
     each line (section 1.4). Then `"vo": [[0.3, "me", "line text", "<FOLDER>/my_voice/01_line1.wav"], ...]`.
3. QA first: `RUN pro_short "<FOLDER>/shorts.json" --stills-only`, then look at every `<id>_QA.jpg`:
   no plate, caption or stamp on a face or head, the game's own subtitles not hidden, nothing cut off at the edges,
   captions inside the frame, the subject kept in the crop (`crop_x`, or pan steps `[[0, 0.43], [21, 0.22]]`).
   Fix and run again until it is clean.
4. Render: `RUN pro_short "<FOLDER>/shorts.json"` (or `--only <id>`). Output: `<out>/<id>_FINAL.mp4`.
5. Spot-check 2 frames of each final with ffmpeg and look at them.
6. Set the style once for all Shorts with top-level `"style"` in shorts.json, or per Short.
7. **Post text for every final:** `RUN clipdesk post N --dir "<FOLDER>" --final "<out>/<id>_FINAL.mp4" --hook "..."
   --score 1-10 --caption "..." --tags "#gta6 #<streamer> #gta6gameplay #shorts" --why "..."` (N = the clip number).
   Caption: English, under 140 characters, true to the clip, ends with a question or a nudge to comment. Tags: 3-6
   (the game, the streamer, one broad tag). Then `RUN clipdesk rank` writes `BEST.md` and `POSTING.md`.

**4K:** set `"out_size": [2160, 3840], "fps": 60` in shorts.json for 4K 60 fps Shorts. If the source is only 1080p,
it is upscaled (lanczos); after a live stream ends, check `yt-dlp -F` on the VOD - if it offers 2160p, download just
the clip ranges in 4K (`--download-sections`) and re-render from those.

## 5. Live streams

1. Start `RUN clipwatch live "<url>"` in the background. It prints `FOLDER: ...` right away and writes `DONE` there
   when the stream ends.
2. Every ~5 minutes (/loop or ScheduleWakeup ~300 s): sections 3-4 on new clips, then `RUN clipdesk rank`. Keep going
   until `DONE` exists, then finish the last clips and rank once more.
3. No clips after 10-15 min of gameplay: check the chat (section 2, spike settings) before waiting longer.
4. If the user says pause, stop the loop and the renders right away and wait; resume only when they say so.
5. Long stream: suggest keeping the PC awake. Never stop the recorder unless the user asks.
6. Members-only or age-restricted streams, Kick and sub-only Twitch need the browser login (`--cookies chrome`, only
   if the user agrees).

## 6. Report

In the user's language, short: moments found, kept vs dropped, the top 3-5 with hook, score and file path, then
`BEST.md`, `POSTING.md` (caption + hashtags to paste) and `CREDITS.txt`. Never post for the user; remind them to
watch each Short first and to post fast.

## No PC? Phone users

This skill needs a PC (Windows, Mac or Linux) with Claude Code. Without a PC or a Claude plan, point them to
**Opus Clip** (free plan, works on a phone): https://www.opus.pro or the OpusClip app. Live clipping, chat spikes,
the Case File style and voice-over stay PC-only (this skill).

## Rules (learned the hard way)

- **No source text on screen** (user rule): never draw "SOURCE · CHANNEL" or any credit line on a Short. The creator
  credits and links the streamer in the description (`POSTING.md`, `CREDITS.txt` and `BEST.md` keep the links). Reposting
  needs permission or fair use; transformative edits help but are no guarantee.
- **One heavy job at a time** (the scripts lock the GPU). A 4K NVENC encode can fail with "out of memory" while other
  apps use the GPU: wait a few seconds and retry; render one Short per run.
- A voice engine can fail on its first start; just run the same edit again (lines are cached).
- Never cover faces or the game's subtitles; check the QA sheet every time before rendering.
- Hooks: 3-6 words, true to the clip, no emoji, no claims about the real streamer. Stamps only on real claims
  (Neon Style); Clean Reel has no stamps at all.
- Never edit `clips.json`, the raw clips or the live recording by hand.
- Output goes to `config.json` -> `output_dir` (default `~/GTA-Clip-Studio/clips`).

## Files

| Path | What |
|---|---|
| `scripts/clipwatch.py` | find streams + cut (find, info, live, vod, scan, cut, fetch); YouTube, Twitch, Kick |
| `scripts/clipdesk.py` | review (pending), drop, post (caption + hashtags), rank (BEST.md + POSTING.md); quick plain edits |
| `scripts/facecam.py` | finds the streamer's facecam box (used by both "stack" = with facecam and "faceless") |
| `scripts/voice.py` | generated voices (male `a`, female `b`) setup and test |
| `scripts/shorts/pro_short.py` | the Shorts editor, both styles (overlay.html + render_overlay.js) |
| `reference/PRO_SHORTS.md` | both styles, shorts.json fields, style rules |
| `reference/EDITOR.md` | review and drop rules, voice-over writing rules |
| `setup/` | installers + `setup.py --check` |
| `config.json` | made by setup: voice mode, voices, encoder, whisper, output folder |
