"""Runs in a Colab cell beside the render:  exec(open('/content/cabin/film/watch.py').read())
Shows progress and hands every 60 finished frames to the browser as one zip, so a lost machine costs little."""
import os, glob, time, zipfile, json
from google.colab import files
R = "/content/cabin/renders"; S = "/content/sent.json"; sent = set(json.load(open(S))) if os.path.exists(S) else set(); STEP = 60; last = ""
while True:
    new = [f for f in sorted(glob.glob(f"{R}/final/*/[0-9][0-9][0-9][0-9].png") + glob.glob(f"{R}/cabins/*[0-9t].png"), key=os.path.getmtime) if f not in sent and time.time() - os.path.getmtime(f) > 5]
    log = open("/content/film.log").read().strip().split("\n") if os.path.exists("/content/film.log") else [""]; end = os.system("pgrep -f film/colab.py > /dev/null") != 0
    if len(new) >= STEP or (end and new):
        z = f"/content/bellona-{len(sent):04d}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as a: [a.write(f, os.path.relpath(f, R)) for f in new]
        files.download(z); sent |= set(new); json.dump(sorted(sent), open(S, "w")); print(time.strftime("%H:%M:%S"), "sent", os.path.basename(z), len(new), "files", os.path.getsize(z) // 10**6, "MB", flush=True)
    g = [l for l in log if "GPU busy" in l][-1:]; line = f"{len(sent) + len(new)} pictures, {log[-1][:90]}"
    if line != last and int(time.time()) % 60 < 11: print(time.strftime("%H:%M:%S"), line, *g, flush=True); last = line
    if end: print("RENDER ENDED:", *log[-3:], sep="\n"); break
    time.sleep(10)
