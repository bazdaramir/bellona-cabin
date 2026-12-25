"""One Colab cell, run again and again:
  import os; os.system('git clone -q --depth 1 https://github.com/bazdaramir/bellona-cabin /content/cabin'); exec(open('/content/cabin/film/go.py').read())
Starts the render if it is not running (setup, cabin pictures, extra film frames), waits a quarter of an hour so the machine never counts as idle, then sends what is new.
Frames listed in film/have.txt are already at home: they get an empty stand-in here, so they are neither rendered nor sent."""
import os, time, json, subprocess
C = "/content/cabin"; running = lambda: os.system("pgrep -f [f]ilm/colab.py > /dev/null") == 0
if not running():
    if not os.path.exists("/content/sent.json"):
        d = f"{C}/renders/final/desktop"; os.makedirs(d, exist_ok=True); L = [f"{d}/{t}.png" for t in open(f"{C}/film/have.txt").read().split()]
        [open(p, "a").close() for p in L if not os.path.exists(p)]; json.dump(L, open("/content/sent.json", "w")); print(len(L), "frames already at home")
    subprocess.Popen(f"cd {C} && python -u film/colab.py setup >> /content/film.log 2>&1 && python -u film/colab.py stills >> /content/film.log 2>&1 && python -u film/colab.py film desktop 345 >> /content/film.log 2>&1", shell=True, start_new_session=True)
    time.sleep(5)
end = time.time() + 60 * float(os.environ.get("GO_MIN", "15"))
while time.time() < end and running(): time.sleep(10)
if os.path.exists("/content/film.log"): exec(open(f"{C}/film/watch.py").read())
else: print("NO LOG: the render never started")
