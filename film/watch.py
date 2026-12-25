"""Run in a Colab cell beside the render:  exec(open('/content/cabin/film/watch.py').read())
Hands all frames finished since the last run to the browser as one zip and ends at once: Colab only downloads while no cell is running."""
import os, glob, time, zipfile, json
from google.colab import files
R = "/content/cabin/renders"; S = "/content/sent.json"; sent = set(json.load(open(S))) if os.path.exists(S) else set()
new = [f for f in sorted(glob.glob(f"{R}/final/*/[0-9][0-9][0-9][0-9].png") + glob.glob(f"{R}/cabins/*[0-9t].png"), key=os.path.getmtime) if f not in sent and time.time() - os.path.getmtime(f) > 5]
print(time.strftime("%H:%M:%S"), len(sent), "sent before,", len(new), "new;", "render running" if os.system("pgrep -f [f]ilm/colab.py > /dev/null") == 0 else "RENDER ENDED")
print(*open("/content/film.log").read().strip().split("\n")[-4:], sep="\n")
if new:
    z = f"/content/bellona-{len(sent):04d}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as a: [a.write(f, os.path.relpath(f, R)) for f in new]
    json.dump(sorted(sent | set(new)), open(S, "w")); print("sending", os.path.basename(z), len(new), "files", os.path.getsize(z) // 10**6, "MB"); files.download(z)
