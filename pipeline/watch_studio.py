# Block until GTA Clip Studio's live folder has NEW (unreviewed) clips, or the stream is DONE.
# Usage: python watch_studio.py <stream_folder>   (a glob like "clips/*_IShowSpeed_*" = follow the newest match; keep_live.sh restarts)
import glob, os, re, shutil, subprocess, sys, time

pat = sys.argv[1]
S = os.environ.get("CLIP_SKILL") or os.path.expanduser("~/.claude/skills/gta-clip-studio")
PY = os.path.join(S, ".venv", "Scripts" if os.name == "nt" else "bin", "python")
env = dict(os.environ, PYTHONIOENCODING="utf-8")
first_new = None

while True:
    d = max(glob.glob(pat), key=os.path.getmtime) if "*" in pat else pat
    if os.path.exists(os.path.join(d, "clips.json")):
        out = subprocess.run([PY, os.path.join(S, "scripts", "run.py"), "clipdesk", "status", "--dir", d],
                             capture_output=True, text=True, env=env, encoding="utf-8", errors="replace").stdout
        new = [l for l in out.splitlines() if l.rstrip().endswith("-> NEW") or "-> NEW " in l]
        # shortcut: weak chat spikes (< x4) were all chat polls/filler on Speed's stream; auto-drop them
        keep = []
        for l in new:
            m = re.search(r"^\s*(\d+)\s.*chat x([\d.]+)", l)
            if m and float(m.group(2)) < 4:
                subprocess.run([PY, os.path.join(S, "scripts", "run.py"), "clipdesk", "drop", m.group(1), "--dir", d,
                                "--note", "auto: weak chat spike (<x4)"], capture_output=True, env=env)
            else:
                keep.append(l)
        new = keep
        # optional argv[2] = batch size: busy chats (Lacy/Marlon) spike every minute; wake once per N clips or 15 min
        batch = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        if new and first_new is None:
            first_new = time.time()
        if new and (len(new) >= batch or time.time() - first_new > 900):
            print("NEW_CLIPS\n" + "\n".join(new), flush=True)
            break
    low = [p for p in (d, "C:/") if shutil.disk_usage(p).free < 10 * 1024**3]  # C: too: renders/temp land there
    if low:
        print("LOW_DISK " + " ".join(low), flush=True)
        break
    if os.path.exists(os.path.join(d, "DONE")) and "*" not in pat:
        print("STUDIO_DONE", flush=True)
        break
    time.sleep(60)
