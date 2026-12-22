"""Download the CC0 Poly Haven assets used by the film and write CREDITS.md.
Plain Python 3 (Blender's bundled python works). Safe to re-run: finished files are skipped.
  tools/blender42/.../python/bin/python.exe film/fetch.py
"""
import json, os, re, hashlib, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
UA = {"User-Agent": "asset-fetch/1.0"}

# id: (texture resolution, what it is used for)
MODELS = {
 "fir_tree_01": ("2k", "fir trees, 3 variants"), "pine_tree_01": ("2k", "pine trees, 3 variants"),
 "fir_sapling_medium": ("1k", "young firs"), "fir_sapling": ("1k", "fir saplings"),
 "pine_sapling_small": ("1k", "pine saplings"),
 "fern_02": ("2k", "ferns"), "grass_medium_01": ("1k", "grass"), "grass_medium_02": ("1k", "dry grass"),
 "dandelion_01": ("1k", "wildflowers"), "flower_ursinia": ("1k", "wildflowers"), "periwinkle_plant": ("1k", "wildflowers"),
 "moss_01": ("1k", "moss tufts"), "shrub_04": ("1k", "undergrowth"),
 "rock_moss_set_01": ("2k", "stones"), "rock_moss_set_02": ("2k", "stones"), "boulder_01": ("2k", "boulder"),
 "tree_stump_01": ("2k", "stump"), "tree_stump_02": ("2k", "stump"),
 "dead_tree_trunk": ("1k", "fallen trunk"), "dead_tree_trunk_02": ("1k", "fallen trunk"),
 "dry_branches_medium_01": ("1k", "dead branches"),
 "tea_set_01": ("2k", "tea cups and pot"), "wooden_axe_03": ("2k", "axe"),
 "wooden_lantern_01": ("1k", "lanterns"), "vintage_oil_lamp": ("1k", "interior lamp"),
 "Rockingchair_01": ("2k", "deck chairs"), "throw_pillows_01": ("1k", "cushions"),
 "book_encyclopedia_set_01": ("1k", "books"), "wicker_basket_01": ("1k", "basket"),
 "modern_arm_chair_01": ("1k", "armchair"), "sofa_02": ("1k", "sofa"), "brass_candleholders": ("1k", "candles"),
}
TEXTURES = {
 "beam_wall_01": ("4k", "cabin logs"), "weathered_brown_planks": ("4k", "deck boards, trim"),
 "oak_wood_planks": ("2k", "interior logs, furniture"), "wood_floor_worn": ("2k", "interior floor and ceiling"),
 "roof_slates_02": ("2k", "roof shakes"), "marble_cliff_05": ("2k", "chimney stones, mountains"),
 "mossy_rock": ("2k", "mossy stones"), "forrest_ground_01": ("2k", "clearing ground"),
 "mud_forest": ("2k", "forest soil"), "forest_ground_04": ("2k", "path soil"), "pine_bark": ("2k", "firewood bark"),
 "wool_boucle": ("1k", "blankets, rug"), "snow_02": ("2k", "snow"),
}
HDRIS = {
 "qwantani_dawn_puresky": ("2k", "blue hour"), "qwantani_sunrise_puresky": ("2k", "sunrise"),
 "kloofendal_48d_partly_cloudy_puresky": ("4k", "day"), "belfast_sunset_puresky": ("4k", "golden hour"),
 "qwantani_dusk_2_puresky": ("2k", "dusk"), "kloppenheim_02_puresky": ("4k", "moonlit night"),
}
SOUND = """
## Sound

All four recordings come from [Freesound](https://freesound.org) and are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (checked on each page).

| Recording | Author | Used for | Licence |
|---|---|---|---|
| [Early summer, czech wood outside the camp, early morning ambiance](https://freesound.org/people/J.Zazvurek/sounds/353311) | J.Zazvurek | birds | CC0 |
| [Noise of wind in tree foliage.](https://freesound.org/people/urupin/sounds/381717) | urupin | wind | CC0 |
| [Night Ambience 01 - Aug 2 2013 - Back Yard](https://freesound.org/people/rgbrobot/sounds/195969) | rgbrobot | crickets | CC0 |
| [Aachen_Burning Fireplace Crackling Fire Sounds.wav](https://freesound.org/people/visionear/sounds/501417) | visionear | fireplace | CC0 |
"""
SKIP = re.compile(r"_(nor_dx|ao|arm|disp|displacement|mask\d*)_\d+k\.", re.I)

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
def api(p): return json.loads(get("https://api.polyhaven.com/" + p))

def flat(tree, acc):
    """Every {url,size,md5} leaf, keyed by basename."""
    for v in tree.values():
        if isinstance(v, dict):
            if "url" in v: acc[os.path.basename(v["url"])] = v
            else: flat(v, acc)
    return acc

def plan(kind, aid, res):
    f = api("files/" + aid); jobs = []; d = os.path.join(OUT, kind, aid)
    if kind == "hdris":
        x = f["hdri"][res]["hdr"]; return [(x["url"], os.path.join(d, os.path.basename(x["url"])), x["md5"])]
    leaves = flat({k: v for k, v in f.items() if k not in ("blend", "gltf", "fbx", "usd", "mtlx")}, {})
    if kind == "models":
        b = f["blend"]; r0 = "1k" if "1k" in b else sorted(b)[0]; b = b[r0]["blend"]
        jobs.append((b["url"], os.path.join(d, aid + ".blend"), b["md5"]))
        for name, inc in b.get("include", {}).items():
            base = os.path.basename(name)
            want = re.sub(r"_\d+k\.\w+$", f"_{res}.jpg", base)
            if SKIP.search(want) : continue
            x = leaves.get(want) or leaves.get(want.replace(".jpg", ".png")) or leaves.get(re.sub(r"_\d+k\.jpg$", "_1k.jpg", want)) or inc
            jobs.append((x["url"], os.path.join(d, "textures", os.path.basename(x["url"])), x["md5"]))
    else:
        for key, v in f.items():
            if key in ("blend", "gltf", "mtlx", "fbx", "usd") or re.fullmatch(r"(?i)nor_dx|ao|arm|spec.*|bump|mask.*", key): continue
            x = v.get(res, {}).get("jpg") or v.get(res, {}).get("png")
            if x: jobs.append((x["url"], os.path.join(d, os.path.basename(x["url"])), x["md5"]))
    return jobs

def fetch(job):
    url, path, md5 = job
    ok = lambda: os.path.exists(path) and hashlib.md5(open(path, "rb").read()).hexdigest() == md5
    if ok(): return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(6):
        try:
            data = get(url)
            open(path, "wb").write(data)
            if ok(): return len(data)
        except Exception as e: err = e
    print("FAILED", url, file=sys.stderr); return 0

if __name__ == "__main__":
    sets = [("models", MODELS), ("textures", TEXTURES), ("hdris", HDRIS)]
    todo = [(k, a, r) for k, s in sets for a, (r, _) in s.items()]
    with ThreadPoolExecutor(12) as ex:
        jobs = [j for js in ex.map(lambda t: plan(*t), todo) for j in js]
        print(len(jobs), "files"); print("downloaded MB", sum(ex.map(fetch, jobs)) / 1e6)
        info = dict(zip([a for _, a, _ in todo], ex.map(lambda t: api("info/" + t[1]), todo)))
    with open(os.path.join(ROOT, "CREDITS.md"), "w", encoding="utf8") as f:
        f.write("# Credits\n\nEvery 3D asset below comes from [Poly Haven](https://polyhaven.com) and is released under "
                "[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) ([Poly Haven licence](https://polyhaven.com/license)).\n"
                "Poly Haven does not require credit; it is given gladly.\n")
        for k, s in sets:
            f.write(f"\n## {k.capitalize()}\n\n| Asset | Author | Used for | Resolution | Licence |\n|---|---|---|---|---|\n")
            for a, (r, use) in s.items():
                f.write(f"| [{info[a]['name']}](https://polyhaven.com/a/{a}) | {', '.join(info[a]['authors'])} | {use} | {r} | CC0 |\n")
        f.write(SOUND)
