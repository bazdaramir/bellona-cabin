"""Colab: render some cabin pictures again beside the film, after git pull:  os.environ['AGAIN'] = 'night' (or 'mist,oak'); exec(open('/content/cabin/film/again.py').read())"""
import os, json, glob, subprocess
C = "/content/cabin"; S = "/content/sent.json"; W = os.environ["AGAIN"].split(","); hit = lambda f: "/cabins/" in f and os.path.basename(f).split("-")[0].split(".")[0] in W
json.dump([f for f in json.load(open(S)) if not hit(f)], open(S, "w")); [os.remove(f) for f in glob.glob(f"{C}/renders/cabins/*.png") if hit(f)]
B = glob.glob(f"{C}/tools/blender-*/blender")[0]; subprocess.Popen("; ".join(f"DENOISE_GPU=1 {B} -b --factory-startup -P {C}/film/cabins.py -- {w} 1920 96" for w in W) + " > /content/again.log 2>&1", shell=True, start_new_session=True)
print("again:", W, subprocess.run("free -m | sed -n 2p; nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, capture_output=True, text=True).stdout)
