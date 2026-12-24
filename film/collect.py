"""Take the zips that the Colab watcher sends to Downloads and unpack them into renders/.   python film/collect.py <stop when this many desktop frames are here>"""
import sys, os, glob, time, zipfile
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders"); D = os.path.expanduser("~/Downloads"); goal = int(sys.argv[1]); t0 = time.time(); seen = time.time()
have = lambda: len(glob.glob(R + "/final/desktop/[0-9][0-9][0-9][0-9].png"))
while have() < goal:
    for z in sorted(glob.glob(D + "/bellona-[0-9][0-9][0-9][0-9]*.zip")):
        try:
            with zipfile.ZipFile(z) as a:
                if a.testzip(): print("DAMAGED", z, flush=True); continue
                names = [n for n in a.namelist() if n.endswith(".png") and ".." not in n and n.split("/")[0] in ("final", "cabins")]; a.extractall(R, names)
        except (zipfile.BadZipFile, PermissionError): continue
        os.makedirs(D + "/bellona-done", exist_ok=True); os.replace(z, D + "/bellona-done/" + os.path.basename(z)); seen = time.time(); print(time.strftime("%H:%M"), os.path.basename(z), len(names), "files; desktop frames", have(), flush=True)
    if time.time() - seen > 60 * 60: print("NOTHING NEW for an hour", flush=True); break
    time.sleep(10)
print("COLLECTED", have(), flush=True)
