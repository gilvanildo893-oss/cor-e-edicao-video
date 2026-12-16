import subprocess, numpy as np, re, json, sys, os
B = r"C:\Users\Givanildo\OneDrive - Amigos do Bem\CATIMBAU 2025 - Biblioteca de Mídia 2025 - Marketing Catimbau\11_NOVEMBRO26\225_PIPAS_POVOADO_SUSUARANA"
V = B + r"\VIDEOS"; R = B + r"\PROJECT\reels"
LUT = (R + r"\susuarana_base.cube").replace("\\", "/").replace(":", "\\:")
src = open(R + r"\montar_reels_v2.py", encoding="utf-8").read()
seg = re.findall(r'\("(\d+)", ([\d.]+), ([\d.]+),', src[src.index("SEG = ["):src.index("CARTELA =")])
extra = sys.argv[1] if len(sys.argv) > 1 else ""   # filtro extra por cena (json) para re-medir
corr = json.load(open(extra)) if extra else {}
def stats(c, s, d):
    out = []
    for f in (0.25, 0.5, 0.75):
        vf = f"lut3d='{LUT}'" + ("," + corr[c] if c in corr else "") + ",scale=480:270,format=rgb24"
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(float(s) + float(d) * f), "-i", f"{V}\\MVI_{c}.MP4",
                            "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"], capture_output=True)
        out.append(np.frombuffer(r.stdout, np.uint8).reshape(-1, 3) / 255.0)
    x = np.concatenate(out)
    Y = x @ [0.2126, 0.7152, 0.0722]
    mx, mn = x.max(1), x.min(1); sat = (mx - mn) / (mx + 1e-6)
    neu = (sat < 0.25) & (Y > 0.2) & (Y < 0.85)          # tons quase neutros para balanço de branco
    rgb = x[neu].mean(0) if neu.sum() > 500 else x.mean(0)
    return dict(p2=float(np.percentile(Y, 2)), p50=float(np.percentile(Y, 50)), p98=float(np.percentile(Y, 98)),
                rg=float(rgb[0] / rgb[1]), bg=float(rgb[2] / rgb[1]), sat=float(np.mean(sat[(Y > 0.1) & (Y < 0.95)])))
res = {}
for c, s, d in seg:
    if c in res: continue
    res[c] = stats(c, s, d); r = res[c]
    print(f"{c} p2 {r['p2']:.3f} p50 {r['p50']:.3f} p98 {r['p98']:.3f} r/g {r['rg']:.3f} b/g {r['bg']:.3f} sat {r['sat']:.3f}", flush=True)
json.dump(res, open(R + ("\\cor_depois.json" if extra else "\\cor_antes.json"), "w"), indent=1)
