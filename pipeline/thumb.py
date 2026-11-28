# Shorts cover/thumbnail: one frame + big 2-line text (Anton), 1080x1920 JPG under 2 MB (YouTube's limit).
# Pick a frame:  python thumb.py sheet <video> <out.jpg>            -> 4x3 contact sheet, timestamps burned in
# Make thumb:    python thumb.py make <video> <secs> "LINE 1" "LINE 2" <out.jpg> [--y 0.62]
#   --y = vertical centre of the text block (0..1). Default sits under the facecam panel (stack layout = top 38%).
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

FF = Path(os.environ.get("FFMPEG_DIR") or os.path.dirname(shutil.which("ffmpeg") or "ffmpeg"))
FONTS = Path(os.environ.get("CLIP_SKILL", Path.home() / ".claude/skills/gta-clip-studio")) / "assets/fonts"


def ff(*a):
    r = subprocess.run([str(FF / "ffmpeg"), "-y", "-v", "error", *map(str, a)], cwd=FONTS, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-800:])


def dur(v):
    return float(subprocess.run([str(FF / "ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                                capture_output=True, text=True).stdout)


def sheet(video, out):
    n = 12
    step = dur(video) / (n + 1)
    vf = (f"fps=1/{step:.3f},scale=360:640,drawtext=fontfile=Inter.ttf:text='%{{pts\\:hms}}':x=10:y=10:fontsize=34:"
          f"fontcolor=yellow:box=1:boxcolor=0x0d0d0d@1.0,tile=4x3")
    ff("-ss", f"{step:.2f}", "-i", Path(video).resolve(), "-vf", vf, "-frames:v", 1, Path(out).resolve())


def make(video, t, l1, l2, out, y=0.62):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "1.txt").write_text(l1.upper(), encoding="utf-8")
    (tmp / "2.txt").write_text(l2.upper(), encoding="utf-8")
    p1, p2 = (str(tmp / f"{i}.txt").replace("\\", "/").replace(":", "\\:") for i in (1, 2))
    fs = 150  # Anton at 150 px fits ~11 chars per line on 1080 wide
    y1 = int(1920 * y) - fs
    txt = ":fontfile=Anton-Regular.ttf:fontsize={fs}:borderw=10:bordercolor=black:x=(w-text_w)/2"
    vf = (f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.08:saturation=1.25,"
          f"drawbox=x=0:y={y1 - 60}:w=iw:h={2 * fs + 150}:color=0x0d0d0d@1.0:t=fill,"
          f"drawtext=textfile='{p1}'{txt.format(fs=fs)}:y={y1}:fontcolor=white,"
          f"drawtext=textfile='{p2}'{txt.format(fs=fs)}:y={y1 + fs + 20}:fontcolor=0xFFD400")
    ff("-ss", t, "-i", Path(video).resolve(), "-vf", vf, "-frames:v", 1, "-q:v", 3, Path(out).resolve())
    assert Path(out).stat().st_size < 2_000_000, "thumbnail over YouTube's 2 MB limit"
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sheet":
        sheet(a[1], a[2])
    else:
        y = float(a[a.index("--y") + 1]) if "--y" in a else 0.62
        make(a[1], a[2], a[3], a[4], a[5], y)
    print("OK", a[-1] if a[0] == "sheet" else a[5])
