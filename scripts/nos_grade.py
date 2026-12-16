"""Grade nó a nó (método do Marcelo), genérico: python nos3.py <config.json>
config: src, t, nome, n1, n2 (janelas/gradientes), n3 (offset RGB), n4 {sat, slice}, n5 (película), zonas {nome: [x0,y0,x1,y1] em fração}."""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, r"D:\PRESTAÇÃO DE CONTAS_FEIRAS E SARDINHAS\_FERRAMENTAS_EDICAO_VIDEO")
from cor_basica import pipeline, auto, LUMA
from cor_avancada import color_slice, pelicula
from janelas import aplicar_janelas

S = "C:/Users/GIVANI~1/AppData/Local/Temp/claude/s/706857681879/scratchpad/agua/"
C = json.load(open(S + sys.argv[1], encoding="utf-8"))
SRC, T = C["src"], float(C["t"])
W, H = 1280, 720
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(T), "-i", SRC, "-frames:v", "1", "-vf",
                      f"scale={W}:{H},format=rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
code = np.frombuffer(raw, "<u2").reshape(H, W, 3) / 65535.0
p = C.get("p_auto") or auto(SRC, max(T - 1, 0), 2.0, externa=C.get("externa", True))
print("auto:", json.dumps(p))


def hue(f):
    r, g, b = f.T
    return (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360


def med(v, n):
    Y = v @ LUMA
    s = f"{n:26s} preto {np.percentile(Y,1):.3f} meio {np.percentile(Y,50):.3f} br {np.percentile(Y,99.5):.3f}"
    for z, (x0, y0, x1, y1) in C.get("zonas", {}).items():
        f = v[int(y0*H):int(y1*H), int(x0*W):int(x1*W)].reshape(-1, 3)
        h = hue(f); c = f.max(1) - f.min(1); l = f @ LUMA
        if z == "rosto":
            m = (h > 5) & (h < 40) & (c > 0.04) & (l > 0.08)
            f, h, c, l = f[m], h[m], c[m], l[m]
        s += f" | {z} L{np.median(l):.2f} H{np.median(h):.0f} C{np.median(c):.2f}"
    print(s)


est = {}
est["0 ANTES (so LUT tecnica)"] = pipeline(code.reshape(-1, 3), p).reshape(H, W, 3)
v = pipeline(code.reshape(-1, 3), dict(p, **C["n1"])).reshape(H, W, 3); est["1 EXPOSICAO e CONTRASTE"] = v
v = aplicar_janelas(v, C["n2"]); est["2 JANELAS (guiar o olho)"] = v
v = np.clip(v * np.array(C["n3"]), 0, 1); est["3 BALANCO (offset)"] = v
Y = (v @ LUMA)[..., None]; v = np.clip(Y + (v - Y) * C["n4"]["sat"], 0, 1)
v = color_slice(v, C["n4"]["slice"]); est["4 SATURACAO por cor"] = v
v = pelicula(v, C["n5"]); est["5 VISUAL (pelicula)"] = v

ims = []
for k, v in est.items():
    med(v, k)
    im = cv2.resize((np.clip(v, 0, 1)[..., ::-1] * 255).astype(np.uint8), (960, 540))
    cv2.putText(im, k, (16, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (0, 0, 0), 6, cv2.LINE_AA)
    cv2.putText(im, k, (16, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (255, 255, 255), 2, cv2.LINE_AA)
    ims.append(im)
nome = C["nome"]
sv = lambda a, f: cv2.imencode(f[-4:], (np.clip(a, 0, 1)[..., ::-1] * 255).astype(np.uint8))[1].tofile(S + f)
sv(est["0 ANTES (so LUT tecnica)"], nome + "_antes.png"); sv(est["5 VISUAL (pelicula)"], nome + "_final.png")
g = np.vstack([np.hstack(ims[0:2]), np.hstack(ims[2:4]), np.hstack(ims[4:6])])
cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(S + nome + "_nos.jpg")
a, b = ims[0], ims[5]
cv2.imencode(".jpg", np.hstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(S + nome + "_AD.jpg")
json.dump(p, open(S + nome + "_p.json", "w"))
