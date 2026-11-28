# One command: stream range -> 4K cut -> cold-open segments -> narration (free voice) -> pro_short render + QA.
# Usage: python make_analysis.py specs/<id>.json [--stills-only]
# Spec: {"id","vod","folder","cut":"h:mm:ss-h:mm:ss","segments":[[a,b],...] (secs inside the cut),
#        "hook":[l1,l2],"topic","vo":[[t,"text"],...] (t = output secs),"cap_script":[[t0,t1,"text"],...],
#        "punches":[...],"notes":[...]}   -> prints the FINAL path. Voice lines are cached by text.
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path(os.environ.get("CLIP_SKILL", Path.home() / ".claude/skills/gta-clip-studio"))
BIN = "Scripts" if os.name == "nt" else "bin"
PY = SKILL / ".venv" / BIN / "python"
TTS = ROOT / "tools/.venv" / BIN / "edge-tts"
VOICE, RATE = "en-US-AndrewMultilingualNeural", "+8%"
FFBIN = Path(os.environ.get("FFMPEG_DIR") or os.path.dirname(shutil.which("ffmpeg") or "ffmpeg"))
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PATH=str(FFBIN) + os.pathsep + os.environ["PATH"])
VO_DIR = ROOT / "work/vo"


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        sys.exit(f"FAILED {cmd[:4]}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout


def voice(text):
    VO_DIR.mkdir(parents=True, exist_ok=True)
    wav = VO_DIR / (hashlib.md5(f"{VOICE}{RATE}{text}".encode()).hexdigest()[:12] + ".wav")
    if wav.exists():
        return wav
    mp3 = wav.with_suffix(".mp3")
    for _ in range(6):  # edge-tts sometimes returns an empty/corrupt file: retry
        subprocess.run([str(TTS), "--voice", VOICE, f"--rate={RATE}", "--text", text, "--write-media", str(mp3)], capture_output=True)
        r = subprocess.run([str(FFBIN / "ffmpeg"), "-y", "-v", "error", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)], capture_output=True)
        if r.returncode == 0 and wav.exists():
            mp3.unlink(missing_ok=True)
            return wav
        time.sleep(8)  # "No audio received" = service throttling; a pause fixes it
    sys.exit(f"voice failed: {text}")


def cut4k(folder, name, rng):
    # 4K cut of a stream range (clipwatch names it NN_hhmmss.mp4; rename to a stable name). Cached.
    cut = folder / f"{name}_cut.mp4"
    if not cut.exists():
        before = set(folder.glob("[0-9][0-9]_*.mp4"))
        run([PY, SKILL / "scripts/run.py", "clipwatch", "cut", "--dir", folder, "--height", "2160", "--no-short", "--clips", f"{rng}@10={name}"])
        new = [p for p in set(folder.glob("[0-9][0-9]_*.mp4")) - before if "_short" not in p.name]
        if not new:
            sys.exit("cut produced no file (YouTube 403? retry later)")
        new[0].rename(cut)
    return cut


def dur(f):
    return float(run([FFBIN / "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).strip())


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    folder = Path(os.path.expandvars(spec["folder"]))  # "$CLIPS_DIR/..." in specs
    sid = spec["id"]
    src = folder / f"{sid}_src.mp4"
    if spec.get("parts"):  # list Shorts: [["h:mm:ss-h:mm:ss", a, b], ...] = several ranges of one VOD, joined in order
        pieces = []
        for i, (rng, a, b) in enumerate(spec["parts"]):
            c = cut4k(folder, f"{sid}_p{i}", rng)
            piece = folder / f"{sid}_p{i}_piece.mp4"
            run([sys.executable, ROOT / "pipeline/segments.py", c, piece, f"{a}-{b}"])
            pieces.append(piece)
        lst = folder / f"{sid}_parts.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'" + chr(10) for p in pieces), encoding="utf-8")
        run([FFBIN / "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", src])
        offs, t = [], 0.0
        for p_ in pieces:
            offs.append(round(t, 2)); t += dur(p_)
        print("  part starts (output secs):", offs)
    else:
        cut = cut4k(folder, sid, spec["cut"])
        run([sys.executable, ROOT / "pipeline/segments.py", cut, src, *[f"{a}-{b}" for a, b in spec["segments"]]])
    total = dur(src)
    vo = []
    for t, text in spec["vo"]:
        w = voice(text)
        vo.append([t, "me", text, str(w).replace("\\", "/")])
        print(f"  vo @{t:5.1f}s  {dur(w):4.1f}s  {text}")
    short = {"id": sid, "source": str(src).replace("\\", "/"), "start": "0:00", "end": f"0:{total:05.2f}" if total < 60 else f"1:{total - 60:05.2f}",
             "crop_rows": [0, 1.0], "crop_x": spec.get("crop_x", 0.5), "hook": spec["hook"], "hook_until": spec.get("hook_until", 2.6), "topic": spec.get("topic", "GTA 6"),
             "punches": spec.get("punches", []), "vo": vo, "cap_script": spec.get("cap_script", []), "notes": spec.get("notes", [])}
    if spec.get("cap_fixes"):  # whisper mishears game lines: [["PERFECT LINE", "PERFECT RUN"], ...]
        short["cap_fixes"] = spec["cap_fixes"]
    if spec.get("sfx"):  # meme sounds on moments: [[t, "bruh"|"boom"|"wow"|"fahh"|"pipe", vol], ...]
        short["sfx"] = spec["sfx"]
    if "vo_label" in spec:  # "" hides the VO speaker chip (campaigns that ban logos)
        short["vo_label"] = spec["vo_label"]
    if spec.get("cam"):  # [x, y, w, h] fractions: lock the facecam box when auto-detect grabs chat too
        short["cam"] = spec["cam"]
    if spec.get("layout"):  # e.g. "full" when the stream itself is full-screen facecam (no panel to stack)
        short["layout"] = spec["layout"]
    out = {"style": "reel", "layout": "stack", "out": str(folder / "shorts").replace("\\", "/"), "out_size": [2160, 3840], "fps": 60, "shorts": [short]}
    sj = folder / f"{sid}.shorts.json"
    sj.write_text(json.dumps(out, indent=1), encoding="utf-8")
    args = [PY, SKILL / "scripts/run.py", "pro_short", sj] + (["--stills-only"] if "--stills-only" in sys.argv else [])
    print(run(args)[-400:])
    print("QA:", folder / "shorts" / f"{sid}_QA.jpg")
    final = folder / "shorts" / f"{sid}_FINAL.mp4"
    if spec.get("callouts"):  # enlarge small game UI (notifications, scan panels) so it reads on a phone
        callouts(spec["callouts"], src, final, "--stills-only" in sys.argv)
    if "--stills-only" not in sys.argv:
        print("FINAL:", final)


def callouts(items, src, final, stills):
    # items: [[x, y, w, h, [[t0, t1], ...]], ...] = box in the 16:9 source; shown 1800 px wide at 80% height while on screen.
    # _src.mp4 shares the final's timeline, so the crop is in sync. Overlays only these windows; rest is untouched pixels.
    fc, last = [], "0:v"
    for i, (x, y, w, h, wins) in enumerate(items):
        en = "+".join(f"between(t,{a},{b})" for a, b in wins)
        fc.append(f"[1:v]crop={w}:{h}:{x}:{y},scale=1800:-2[c{i}];[{last}][c{i}]overlay=(W-w)/2:H*0.80-h/2:enable='{en}'[v{i}]")
        last = f"v{i}"
    if stills:  # QA: one frame per callout window, from the source only (no final yet)
        for i, (x, y, w, h, wins) in enumerate(items):
            print("  callout", i, "windows", wins)
        return
    tmp = final.with_name(final.stem + "_co.mp4")
    run([FFBIN / "ffmpeg", "-y", "-v", "error", "-i", final, "-i", src, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "0:a",
         *os.environ.get("CALLOUT_ENC", "-c:v h264_nvenc -preset p5 -cq 18 -b:v 0").split(), "-c:a", "copy", tmp])
    tmp.replace(final)


if __name__ == "__main__":
    main()
