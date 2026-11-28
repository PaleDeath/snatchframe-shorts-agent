# Write work/post/fill_<id>.js from studio/fill_template_draft.js with a title + description (credit block appended).
# python studio/mk.py <id> "<title>" "<desc>" "<streamer>" <streamer channel url> <full stream url> ["#tags"]
import json, os, sys
k, title, desc, credit_name, credit_url, stream = sys.argv[1:7]
tags = sys.argv[7] if len(sys.argv) > 7 else "#gta6 #gtavi #gaming"
tail = f"\n\nCredit: {credit_name} — {credit_url}\nFull stream: {stream}\n\nSubscribe to {os.environ.get('CHANNEL_NAME', 'us')} for daily GTA 6 clips.\n\n{tags}"
assert len(title) <= 100
T = open(os.path.join(os.path.dirname(__file__), "fill_template_draft.js"), encoding="utf-8").read()
os.makedirs("work/post", exist_ok=True); open(f"work/post/fill_{k}.js", "w", encoding="utf-8").write(T.replace("__TITLE__", json.dumps(title, ensure_ascii=False)).replace("__DESC__", json.dumps(desc + tail, ensure_ascii=False)))
print("ok", len(title))
