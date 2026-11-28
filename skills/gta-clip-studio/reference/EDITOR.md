# Editing rules (Clip Desk)

You turn raw clips into finished 9:16 Shorts. The raw clips come from `clipwatch` (16:9 cut + captions + a quick 9:16)
in a stream folder. You write only through `clipdesk`, which keeps `review.json` and `final/`.

## For each new clip

1. `RUN clipdesk pending --dir "<FOLDER>"` gives the chat at the spike, the transcript with seconds, and a frame sheet
   (8 frames with timestamps). **Look at the frame sheet** with Read, and read the transcript and chat. Work out what
   actually happened.
   Edited videos (narrated, not streams) have no chat: judge them by the transcript and frames alone.
2. **Drop** it when nothing happened on screen or in speech: giveaway or "hi from X" chat waves, raids, spam, a menu or
   loading screen, dead air, an ad read.
   `RUN clipdesk drop N --dir "<FOLDER>" --note "why"`
3. **Edit** it when there is a real moment (a funny line, a fail, a clutch play, rage, a big reveal, a reaction):
   `RUN clipdesk edit N --dir "<FOLDER>" --hook "..." --score 1-10 --trim START END --zoom-at S --note "what happens"`
   - `--hook`: in English unless the user wants another language. 3-6 words that make people want to watch and stay
     true to the clip. No emoji (the font can't draw them).
   - `--trim`: seconds inside the clip. Start 1-2 s before the setup and end right after the payoff. Usually 15-45 s;
     cut dead air at both ends.
   - `--zoom-at`: the second **in the raw clip** (same clock as `--trim` and `pending`) where the payoff or reaction
     lands. The punch-in zoom fires there. If left out, it uses the `@N` from `cut`, or just before the chat spike.
   - `--no-captions`: when the source already has captions burned into the picture (look at the frame sheet).
     Without it the short shows two caption tracks.
   - `--score`: 9-10 could go viral, 7-8 solid, 5-6 filler. Below 5, drop the clip instead.
4. After each batch: `RUN clipdesk rank --dir "<FOLDER>"`.

## Sound: the user's choice (three options, asked for every link)

### 1. In-game sound only (default)
No voice-over. The game's dialogue, sound and music play exactly as they are. Captions follow the game dialogue, with
the wording taken from the game's on-screen subtitles. The edit follows what the game shows and tells.

### 2. In-game sound + our voice-over (male `a` + female `b`)
Write a script per clip about what the scene shows: who, where, what happens, what is new in GTA 6. Then show all
scripts to the user and wait for OK before generating.
- One line about every 3-6 s, 6-14 words each, `a` and `b` taking turns like a duo.
- Line 1 (around 0.3 s) sets up the scene. Never talk over the payoff or an important game line.
- Plain English, witty, true to what's on screen. No swearing, nothing invented, nothing about the real streamer.
- The game ducks under the voices and comes back up in the gaps. Captions show each voice in its colour.

### 3. In-game sound + the user's own voice
Write the script the same way and show it. The user records each line as its own file (`NN_line1.wav` ...) in
`<FOLDER>/my_voice/`. Use them as `[seconds, "me", text, file]` lines in shorts.json.

## Quality check

Now and then, grab 2 frames from a finished short (full paths, saved in `review/`, never in `final/`) and look at them:
`ffmpeg -v error -y -ss 2 -i "<FOLDER>/final/NN_final.mp4" -frames:v 1 "<FOLDER>/review/NN_check_2s.jpg"`
Check that the hook is readable, there's only one caption track, captions don't sit on faces, and the zoom doesn't
cut the action out.

## Rules

- Never touch `clips.json`, the raw clips or the recording, and never stop a running `clipwatch live`.
- Heavy jobs are locked automatically (gpulock), so captions and encodes never overlap. Don't start other heavy jobs.
- Every upload credits and links the streamer (`CREDITS.txt`, the link column in `BEST.md`).
- Report to the user: clips in, kept vs dropped, top 3-5 with hook + score + file path, anything that looked off.
