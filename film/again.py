"""Colab: stop, take the newest scripts, and go on with fresh cabin pictures:  exec(open('/content/cabin/film/again.py').read())   (first: git pull)"""
import os, json, glob, time
os.system("pkill -f [f]ilm/colab.py; pkill -x blender; sleep 3"); S = "/content/sent.json"
json.dump([f for f in json.load(open(S)) if "/cabins/" not in f], open(S, "w")); [os.remove(f) for f in glob.glob("/content/cabin/renders/cabins/*.png")]
print("cabin pictures again"); exec(open("/content/cabin/film/go.py").read())
