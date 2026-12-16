"""Mede movimento de câmera (tremido) e foco quadro a quadro de cada clipe.
Saída: tremido.json + linha do tempo em texto (blocos de 0,5 s).
 '.' estável  'o' movimento suave (pan)  'x' tremido  '#' tremido forte   minúscula 'b' = desfocado
"""
import json, os, subprocess, sys
import numpy as np, cv2

base, out = sys.argv[1], sys.argv[2]
subs = sys.argv[3:] if len(sys.argv) > 3 else ["01_CENAS_DA_EMPRESA", "02_APOIO_GENERICO"]
w, h = 480, 270
res = {}
for sub in subs:
    d = os.path.join(base, sub)
    for f in sorted(os.listdir(d)):
        src = os.path.join(d, f)
        fps = 24000 / 1001
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                             stdout=subprocess.PIPE)
        prev = None
        win = cv2.createHanningWindow((w, h), cv2.CV_32F)
        dx, dy, sharp = [], [], []
        while True:
            buf = p.stdout.read(w * h)
            if len(buf) < w * h:
                break
            g = np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
            sharp.append(cv2.Laplacian(g, cv2.CV_32F).var())
            if prev is not None:
                (sx, sy), _ = cv2.phaseCorrelate(prev, g, win)
                dx.append(sx); dy.append(sy)
            else:
                dx.append(0.0); dy.append(0.0)
            prev = g
        p.wait()
        dx, dy, sharp = np.array(dx), np.array(dy), np.array(sharp)
        # tremido = parte de alta frequência do deslocamento (deslocamento - média móvel de ~0,5 s)
        k = 12
        ker = np.ones(k) / k
        sdx, sdy = np.convolve(dx, ker, "same"), np.convolve(dy, ker, "same")
        jit = np.hypot(dx - sdx, dy - sdy)  # px (em 480p) por quadro
        pan = np.hypot(sdx, sdy)
        n = len(dx)
        step = int(round(fps / 2))
        line = ""
        blocks = []
        smed = np.median(sharp) if n else 1
        for i in range(0, n, step):
            j = jit[i:i + step].mean(); pv = pan[i:i + step].mean(); sh = sharp[i:i + step].mean()
            if j > 1.6: c = "#"
            elif j > 0.7: c = "x"
            elif pv > 1.2: c = "o"
            else: c = "."
            if sh < 0.45 * smed: c = "b"
            line += c
            blocks.append({"t": round(i / fps, 2), "jit": round(float(j), 2), "pan": round(float(pv), 2), "sharp": round(float(sh), 1)})
        key = f"{sub}/{f}"
        res[key] = {"dur": round(n / fps, 2), "blocos": blocks, "linha": line}
        print(f"{key:40s} {n / fps:5.1f}s |{line}|", flush=True)
json.dump(res, open(out, "w"), indent=0)
