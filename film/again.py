"""Colab, after git pull: render some cabin pictures again, then go on with the film (one after the other: the machine has memory for two Blenders only).
  os.environ['AGAIN'] = 'mist-1,day-3,night'; exec(open('/content/cabin/film/again.py').read())"""
import os, json, glob, subprocess
C = "/content/cabin"; S = "/content/sent.json"; W = os.environ["AGAIN"].split(","); hit = lambda f: "/cabins/" in f and os.path.basename(f)[:-4] in W
os.system("pkill -f [a]gain.log; pkill -f [f]ilm/colab.py; pkill -x blender; sleep 3"); print(subprocess.run("pgrep -c blender; free -m | sed -n 2p", shell=True, capture_output=True, text=True).stdout)
json.dump([f for f in json.load(open(S)) if not hit(f)], open(S, "w")); [os.remove(f) for f in glob.glob(f"{C}/renders/cabins/*.png") if hit(f)]
B = glob.glob(f"{C}/tools/blender-*/blender")[0]; run = lambda w: f"DENOISE_GPU=1 {B} -b --factory-startup -P film/cabins.py -- {w.split('-')[0]} 1920 96 {(w.split('-') + ['1'])[1]} >> /content/again.log 2>&1"
subprocess.Popen(f"cd {C}; " + "; ".join(map(run, W)) + "; python -u film/colab.py film desktop 345 >> /content/film.log 2>&1", shell=True, start_new_session=True); print("again:", W)
