"""The film as an even 60 fps video for the site's play button.   py film/video.py [out.mkv] [first tick] [last tick]
One video frame per tick of the film clock. Rendered frames are used as they are; the ticks between two of them are built by
warping both neighbours along dense optical flow (sub-pixel, so slow parts stay even) and trusting the side that can see the spot.
Needs: opencv-python, numpy, ffmpeg. The site files are then encoded by web/scripts/video.mjs."""
import json, os, subprocess, sys, time
from multiprocessing import Pool
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(ROOT, 'renders', 'final', 'desktop')
CW, CH = 1920, 1080   # the whole picture, so it lies exactly over the frames the visitor scrolls through

def read(t): return cv2.imdecode(np.fromfile(os.path.join(SRC, f'{t:04d}.png'), np.uint8), cv2.IMREAD_COLOR)
def crop(a): h, w = a.shape[:2]; y, x = (h - CH) // 2, (w - CW) // 2; return a[y:y + CH, x:x + CW]
def flow(a, b):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); d.setVariationalRefinementIterations(5)
    return d.calc(a, b, None)
def warp(a, X, Y, how=cv2.INTER_LINEAR): return cv2.remap(a, X, Y, how, borderMode=cv2.BORDER_REPLICATE)

def pair(job):
    cv2.setNumThreads(2); a, b = job; A = read(a); out = [crop(A).tobytes()]; n = b - a
    if n == 1: return b''.join(out)
    B = read(b); g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (A, B)]; f01, f10 = flow(*g), flow(g[1], g[0]); h, w = g[0].shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    def trust(f, r):   # there and back again: small error = both frames see this spot
        q = warp(r, gx + f[..., 0], gy + f[..., 1]); e = ((f + q) ** 2).sum(2); return cv2.GaussianBlur(np.exp(-e / 2.), (0, 0), 1.2)
    c0, c1 = trust(f01, f10), trust(f10, f01)
    def back(f, s):    # where does this spot of the in-between picture come from
        v = -s * f
        for _ in range(3): v = -s * warp(f, gx + v[..., 0], gy + v[..., 1])
        return gx + v[..., 0], gy + v[..., 1]
    for k in range(1, n):
        t = k / n; X0, Y0 = back(f01, t); X1, Y1 = back(f10, 1 - t)
        def seen(X, Y): return ((X >= 0) & (X <= w - 1) & (Y >= 0) & (Y <= h - 1)).astype(np.float32)
        w0 = (1 - t) * (warp(c0, X0, Y0) * seen(X0, Y0) + .002); w1 = t * (warp(c1, X1, Y1) * seen(X1, Y1) + .002); m = (w1 / (w0 + w1))[..., None]
        P, Q = warp(A, X0, Y0, cv2.INTER_LANCZOS4).astype(np.float32), warp(B, X1, Y1, cv2.INTER_LANCZOS4).astype(np.float32)
        out.append(crop(np.clip(P + (Q - P) * m + .5, 0, 255).astype(np.uint8)).tobytes())
    return b''.join(out)

if __name__ == '__main__':
    T = json.load(open(os.path.join(ROOT, 'web', 'src', 'film.json')))['desktop']['ticks']; dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'video', 'master.mkv')
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (T[0], T[-1]); T = [t for t in T if lo <= t <= hi]; os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True); t0 = time.time()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{CW}x{CH}', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', '-pix_fmt', 'yuv444p', '-colorspace', 'bt709', dst], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('JOBS', 5))) as pool:
        for i, x in enumerate(pool.imap(pair, list(zip(T, T[1:])))):
            p.stdin.write(x)
            if i % 50 == 0: print(i, '/', len(T) - 1, f'{time.time() - t0:.0f} s', flush=True)
    p.stdin.write(crop(read(T[-1])).tobytes()); p.stdin.close(); p.wait(); print('done', hi - lo + 1, 'frames', f'{time.time() - t0:.0f} s')
