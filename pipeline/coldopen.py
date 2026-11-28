# Build a cold-open source: [peak moment] + [setup ... payoff] in one file, for pro_short.
# Usage: python coldopen.py <src.mp4> <peak_start> <peak_len> <main_start> <main_end> <out.mp4>
# Times in seconds (within src). Shorts research: the hook window is 1-2 s, so show the result first.
import os, shutil, subprocess, sys

FF = os.path.join(os.environ.get("FFMPEG_DIR") or os.path.dirname(shutil.which("ffmpeg") or "ffmpeg"), "ffmpeg")


def build(src, ps, pl, ms, me, out):
    ps, pl, ms, me = map(float, (ps, pl, ms, me))
    assert pl > 0 and me > ms, "bad times"
    fc = (f"[0:v]trim={ps}:{ps + pl},setpts=PTS-STARTPTS[v0];[0:a]atrim={ps}:{ps + pl},asetpts=PTS-STARTPTS,afade=t=out:st={pl - 0.15}:d=0.15[a0];"
          f"[0:v]trim={ms}:{me},setpts=PTS-STARTPTS[v1];[0:a]atrim={ms}:{me},asetpts=PTS-STARTPTS,afade=t=in:d=0.15[a1];"
          "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    subprocess.run([FF, "-y", "-v", "error", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "aac", "-b:a", "256k", out], check=True)
    return pl  # offset: main section starts at this time in the output


if __name__ == "__main__":
    off = build(*sys.argv[1:7])
    print(f"OK main offset {off:.2f}s -> {sys.argv[6]}")
