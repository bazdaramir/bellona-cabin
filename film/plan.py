"""Which moments of the flight get a frame.   python film/plan.py <desktop|mobile> [pass]   -> lines of ticks still missing, 12 per line
Time is counted in ticks, 12 per base interval, and a frame file is named after its tick. Pass 1 is the even base film; pass 2 adds
frames where the camera turns fastest (the room); pass 3 doubles the approach and the circle; passes 4 (room) and 5 (circle) double again, for as long as the GPU lasts. Fewer frames where the picture hardly moves."""
import sys, os
N = dict(desktop=240, mobile=150); SUB = 12
def splits(kind, i):
    """[(frames per base interval, pass that adds them)], coarse to fine."""
    t = (i + .5) / (N[kind] - 1)
    if t < .09 or .753 <= t < .84: return []
    if t >= .84: return [(3 if t >= .89 else 2, 2)] + ([(6 if t >= .89 else 4, 4)] if kind == "desktop" else [])
    return [(2, 3)] + ([(4, 5)] if kind == "desktop" and .18 <= t < .70 else [])
def ticks(kind, upto=9):
    o = {}
    for i in range(N[kind]):
        o[i * SUB] = 1
        if i < N[kind] - 1:
            for k, p in splits(kind, i):
                for j in range(1, k): o.setdefault(i * SUB + SUB * j // k, p)
    return {t: p for t, p in o.items() if p <= upto}
if __name__ == "__main__":
    kind = sys.argv[1]; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "final", kind); T = ticks(kind)
    if len(sys.argv) > 2 and sys.argv[2] == "count": print({p: sum(q == p for q in T.values()) for p in range(1, 6)}, len(T)); sys.exit()
    L = [t for t, p in sorted(T.items()) if len(sys.argv) < 3 or p == int(sys.argv[2])]; L = [t for t in L if not os.path.exists(os.path.join(d, f"{t:04d}.png"))]
    for a in range(0, len(L), 12): print(",".join(map(str, L[a:a + 12])))
