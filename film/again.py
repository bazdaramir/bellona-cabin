"""Colab: render the cabin pictures again beside the film, after a change in cabin.py or props.py:  exec(open('/content/cabin/film/again.py').read())"""
import os, json, glob, subprocess
C = "/content/cabin"; S = "/content/sent.json"; print(subprocess.run("free -m | sed -n 2p; nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, capture_output=True, text=True).stdout)
json.dump([f for f in json.load(open(S)) if "/cabins/" not in f], open(S, "w")); [os.remove(f) for f in glob.glob(f"{C}/renders/cabins/*.png")]
subprocess.Popen(f"cd {C} && python -u film/colab.py stills >> /content/stills.log 2>&1", shell=True, start_new_session=True); print("cabin pictures again")
