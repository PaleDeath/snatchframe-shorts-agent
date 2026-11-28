# Stitch several time ranges of one clip into a new source (cold open, cut dead air), for pro_short.
# Usage: python segments.py <src.mp4> <out.mp4> a-b c-d ...   (seconds inside src)
# Prints the output start time of every segment so captions/VO can be placed.
# Cuts each segment on its own (one 4K decoder at a time; a single filter graph ran out of memory), then joins them.
import os, shutil, subprocess, sys, tempfile

FF = os.path.join(os.environ.get("FFMPEG_DIR") or os.path.dirname(shutil.which("ffmpeg") or "ffmpeg"), "ffmpeg")
ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "60",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"]


def starts_of(f):
    # {"video": t, "audio": t} stream start times
    r = subprocess.run([FF[:-len("ffmpeg")] + "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time",
                        "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split()
    return {k: float(v) for k, v in (x.split(",") for x in r if "," in x and x.split(",")[1] not in ("", "N/A"))}


def build(src, out, segs):
    # Live auto-clips can start mid-GOP: video begins seconds after audio (K01 2026-11-20: 3.87 s).
    # Cutting before the first video frame froze the opening AND left audio ~3.8 s ahead. Never cut before it.
    s0 = starts_of(src)
    v0 = s0.get("video", 0.0) - s0.get("audio", 0.0)
    tmp = tempfile.mkdtemp(prefix="segs_")
    files, starts, t = [], [], 0.0
    for i, (a, b) in enumerate(segs):
        assert b > a, f"bad segment {a}-{b}"
        if a < v0 + 0.05:
            sys.exit(f"segment {a}-{b} starts before the first video frame ({v0:.2f}s in {src}); start it at >= {v0 + 0.05:.2f}")
        f = os.path.join(tmp, f"s{i}.mp4")
        d = b - a
        subprocess.run([FF, "-y", "-v", "error", "-ss", f"{a}", "-i", src, "-t", f"{d}",
                        "-af", f"afade=t=in:d=0.08,afade=t=out:st={max(d - 0.08, 0)}:d=0.08", *ENC, f], check=True)
        so = starts_of(f)
        if abs(so.get("video", 0) - so.get("audio", 0)) > 0.05:
            sys.exit(f"A/V start mismatch in segment {a}-{b}: {so}")
        files.append(f)
        starts.append(round(t, 2))
        t += d
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{f.replace(os.sep, '/')}'\n" for f in files)
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    for f in files + [lst]:
        os.remove(f)
    os.rmdir(tmp)
    return starts, round(t, 2)


if __name__ == "__main__":
    segs = [tuple(map(float, s.split("-"))) for s in sys.argv[3:]]
    starts, total = build(sys.argv[1], sys.argv[2], segs)
    for (a, b), s in zip(segs, starts):
        print(f"src {a:.2f}-{b:.2f} -> out {s:.2f}")
    print(f"TOTAL {total:.2f}s -> {sys.argv[2]}")
