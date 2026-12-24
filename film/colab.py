"""Render the film on a Google Colab GPU, straight from the public repository. Nothing is uploaded: the CC0 assets come from Poly Haven and the scene is built from these scripts.
  !git clone -q https://github.com/bazdaramir/bellona-cabin /content/cabin
  !python -u /content/cabin/film/colab.py setup                        Blender, assets, scene (about 10 minutes, once per machine)
  !python -u /content/cabin/film/colab.py test 1440,2700               a few real frames, to measure
  !python -u /content/cabin/film/colab.py film desktop [mobile]        every missing frame; finished frames are skipped
  !python -u /content/cabin/film/colab.py stills                       the cabin pictures
If Drive is mounted, frames go to MyDrive/bellona-cabin, so a lost machine loses nothing: run setup and film again."""
import os, sys, glob, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = "4.2.23"; T = os.path.join(R, "tools"); B = f"{T}/blender-{V}-linux-x64/blender"; DRIVE = "/content/drive/MyDrive"
sh = lambda c: subprocess.run(c, shell=True, check=True); now = lambda: time.strftime("%H:%M:%S")
py = lambda: glob.glob(f"{T}/blender-{V}-linux-x64/4.2/python/bin/python3*")[0]
KEEP = ("SHOT", "ALLDONE", "DEVICE", "BUILT", "SLIM", "MISSING", "Error", "error", "Traceback", "  File", "Killed")
def blender(*a, log="colab.log"):
    os.makedirs(f"{R}/renders/logs", exist_ok=True); done = False
    with open(f"{R}/renders/logs/{log}", "a") as f:
        p = subprocess.Popen([B, "-b", *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, DENOISE_GPU="1"))
        for l in p.stdout:
            if any(k in l for k in KEEP): f.write(l); f.flush(); print(now(), l.rstrip()[:200], flush=True); done |= "ALLDONE" in l
    return p.wait() == 0 and done
def out():
    d = f"{R}/renders"; os.makedirs(d, exist_ok=True)
    if not os.path.isdir(DRIVE): print("Drive is not mounted: frames stay on this machine", flush=True); return
    for n in ("final", "cabins"):
        s = f"{DRIVE}/bellona-cabin/{n}"; os.makedirs(s, exist_ok=True)
        if not os.path.islink(f"{d}/{n}"):
            if os.path.isdir(f"{d}/{n}"): sh(f"cp -rn {d}/{n}/. {s}/ && mv {d}/{n} {d}/{n}_local")
            os.symlink(s, f"{d}/{n}")
def setup():
    os.makedirs(T, exist_ok=True); sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; nproc; free -g | sed -n 2p")
    sh("apt-get -qq update >/dev/null 2>&1; apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 xz-utils >/dev/null 2>&1; true")
    if not os.path.exists(B): sh(f"curl -sSf https://download.blender.org/release/Blender4.2/blender-{V}-linux-x64.tar.xz | tar -xJ -C {T}")
    print(now(), "blender ready", flush=True); sh(f"{py()} {R}/film/fetch.py"); print(now(), "assets ready", flush=True)
    if not os.path.exists(f"{R}/film/build/library.blend"): blender("--factory-startup", "--python-exit-code", "3", "-P", f"{R}/film/assets.py")
    if not os.path.exists(f"{R}/film/build/scene.blend"): blender("--factory-startup", "--python-exit-code", "3", "-P", f"{R}/film/render.py", "--", "build")
    sh(f"ls -la {R}/film/build/*.blend"); print(now(), "SETUP DONE", flush=True)
def film(kind):
    out(); base = f"{R}/renders/final/{kind}"
    for p in "123":
        for _ in range(4):
            L = subprocess.run([py(), f"{R}/film/plan.py", kind, p], capture_output=True, text=True, check=True).stdout.split(); t = ",".join(L)
            if not t: break
            print(now(), kind, "pass", p, t.count(",") + 1, "frames to go", flush=True)
            for a in range(0, len(L), 5): blender(f"{R}/film/build/scene.blend", "--python-exit-code", "3", "-P", f"{R}/film/render.py", "--", "ticks", kind, ",".join(L[a:a + 5]))   # a fresh Blender every 60 frames keeps memory flat
        print(now(), "PASS", p, kind, "done", flush=True)
    print(now(), "FILM DONE", kind, len(glob.glob(base + "/[0-9]*.png")), flush=True)
a = sys.argv[1:]
if a[0] == "setup": setup()
elif a[0] == "test": blender(f"{R}/film/build/scene.blend", "--python-exit-code", "3", "-P", f"{R}/film/render.py", "--", "ticks", "desktop", a[1], *(a[2:3] or ["40"]), "colab_test")
elif a[0] == "film": [film(k) for k in (a[1:] or ["desktop"])]
elif a[0] == "stills": out(); [blender("--factory-startup", "-P", f"{R}/film/cabins.py", "--", c, "1920", "96") for c in ("mist", "oak", "peak", "day", "night")]
