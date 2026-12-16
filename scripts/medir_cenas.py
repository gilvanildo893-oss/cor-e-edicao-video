"""Mede cada segmento renderizado (_seg/vXX.mp4): luz média, mediana, % estourado, % preto e tom (temperatura)."""
import glob, json, os, subprocess, sys
import numpy as np

seg_dir = sys.argv[1]
roteiro = json.load(open(sys.argv[2], encoding="utf-8-sig"))
W, H = 320, 180
res = []
for i, v in enumerate(roteiro["video"]):
    f = os.path.join(seg_dir, f"v{i:02d}.mp4")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps=4,scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    px = np.frombuffer(raw, np.uint8).reshape(-1, 3) / 255.0
    Y = px @ np.array([0.2126, 0.7152, 0.0722])
    rb = (px[:, 0].mean() - px[:, 2].mean())
    nome = os.path.basename(v["src"])[:22] + (" (acervo)" if v.get("pronto") else "")
    r = dict(i=i, nome=nome, media=float(Y.mean()), mediana=float(np.median(Y)), p95=float(np.percentile(Y, 95)),
             estouro=float((Y > 0.96).mean()), preto=float((Y < 0.04).mean()), quente=float(rb), sat=float((px.max(1) - px.min(1)).mean()))
    res.append(r)
    print(f"v{i:02d} {nome:32s} média {r['media']:.2f} | mediana {r['mediana']:.2f} | p95 {r['p95']:.2f} | "
          f"estourado {r['estouro']:5.1%} | preto {r['preto']:5.1%} | quente(R-B) {r['quente']:+.3f} | sat {r['sat']:.2f}")
json.dump(res, open(os.path.join(seg_dir, "medidas.json"), "w"), indent=1)
