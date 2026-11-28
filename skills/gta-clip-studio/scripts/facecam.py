#!/usr/bin/env python
"""
Facecam finder for the "stack" layout (facecam panel on top, gameplay below).

  python facecam.py VIDEO [--start S] [--dur D] [--share 0.38] [--sheet out.jpg]

Prints the facecam box as fractions of the frame:  CAM: x,y,w,h   (put it in shorts.json as "cam": [x, y, w, h])
or  CAM: none  when there is no steady facecam (pure gameplay, a cutscene, a podcast with a big face).

How it works: ~16 small frames are sampled with ffmpeg and faces are found with OpenCV (YuNet when its model is
installed, else OpenCV's built-in Haar cascade). A streamer's facecam is the face that stays in the SAME place in most
frames; game characters move around, so they don't count. The box is centred on that face and shaped like the top
panel, so the cam is never squashed.
"""
import argparse, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ASSETS, duration, log, video_size  # noqa: E402

SAMPLE_W = 640


def frames(path, start, dur, n=16):
    import numpy as np
    w, h = video_size(path)
    sh = int(round(h * SAMPLE_W / w / 2)) * 2
    fps = max(n / max(dur, 1.0), 0.05)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(path), "-an",
                          "-vf", f"fps={fps:.4f},scale={SAMPLE_W}:{sh}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True).stdout
    size = SAMPLE_W * sh * 3
    k = len(raw) // size
    return np.frombuffer(raw[:k * size], np.uint8).reshape(k, sh, SAMPLE_W, 3), (w, h)


def detect_faces(imgs):
    """[(frame_index, x, y, w, h)] in sample pixels."""
    import cv2
    import numpy as np
    out = []
    if not len(imgs):
        return out
    h, w = imgs.shape[1:3]
    model = ASSETS / "models" / "face_yunet.onnx"
    if model.exists() and hasattr(cv2, "FaceDetectorYN"):
        det = cv2.FaceDetectorYN.create(str(model), "", (w, h), 0.7, 0.3, 50)
        for i, f in enumerate(imgs):
            _, found = det.detect(np.ascontiguousarray(f))
            for r in ([] if found is None else found):
                if r[2] > 8 and r[3] > 8:
                    out.append((i, float(r[0]), float(r[1]), float(r[2]), float(r[3])))
        return out
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    for i, f in enumerate(imgs):
        gray = cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_BGR2GRAY)
        for (x, y, fw, fh) in casc.detectMultiScale(gray, 1.1, 6, minSize=(18, 18)):
            out.append((i, float(x), float(y), float(fw), float(fh)))
    return out


def find_cam(path, start=0.0, dur=None, share=0.38, out_w=1080, out_h=1920):
    """Facecam box [x, y, w, h] (fractions of the source frame) shaped like the top panel, or None."""
    import numpy as np
    dur = dur or max(1.0, duration(path) - start)
    imgs, (srcw, srch) = frames(path, start, dur)
    n = len(imgs)
    if n < 4:
        return None
    sh, sw = imgs.shape[1:3]
    faces = [f for f in detect_faces(imgs) if f[3] < sw * 0.30]      # big faces = podcast / cutscene, not a cam
    if not faces:
        return None
    # group faces whose centres stay within ~6% of the width: the facecam is the group seen in the most frames
    best = []
    for _, x, y, w, h in faces:
        cx, cy = x + w / 2, y + h / 2
        grp = [f for f in faces if abs(f[1] + f[3] / 2 - cx) < sw * 0.06 and abs(f[2] + f[4] / 2 - cy) < sh * 0.08]
        if len({f[0] for f in grp}) > len({f[0] for f in best}):
            best = grp
    seen = len({f[0] for f in best})
    if seen < max(3, n * 0.45):
        return None
    arr = np.array([f[1:] for f in best])
    x, y, w, h = np.median(arr, axis=0)
    cx, cy = x + w / 2, y + h / 2
    panel = out_w / (int(out_h * share) // 2 * 2)                     # width / height of the top panel
    bh = min(h * 2.6, sh)                                              # head + shoulders, inside the cam frame
    bw = min(bh * panel, sw)
    bh = bw / panel
    bx = min(max(cx - bw / 2, 0), sw - bw)
    by = min(max(cy - bh * 0.45, 0), sh - bh)
    return [round(float(v), 4) for v in (bx / sw, by / sh, bw / sw, bh / sh)]


def main():
    p = argparse.ArgumentParser(description="find the streamer's facecam box for the stack layout")
    p.add_argument("video")
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--dur", type=float)
    p.add_argument("--share", type=float, default=0.38, help="height share of the top (cam) panel, 0.25-0.5")
    p.add_argument("--sheet", help="save a frame with the found box drawn on it (to check)")
    a = p.parse_args()
    cam = find_cam(a.video, a.start, a.dur, a.share)
    print("CAM: " + (",".join(map(str, cam)) if cam else "none"))
    if cam and a.sheet:
        w, h = video_size(a.video)
        x, y, bw, bh = (int(cam[0] * w), int(cam[1] * h), int(cam[2] * w), int(cam[3] * h))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a.start + (a.dur or 4) / 2:.2f}", "-i", a.video,
                        "-frames:v", "1", "-vf", f"drawbox={x}:{y}:{bw}:{bh}:color=yellow:t=6,scale=960:-2", a.sheet])
        log(f"check: {a.sheet}")


if __name__ == "__main__":
    main()
