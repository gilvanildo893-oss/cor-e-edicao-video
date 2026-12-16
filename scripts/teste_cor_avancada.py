"""Teste das ferramentas novas num quadro: básico x color slice x película x janelas x two-strip."""
import sys, subprocess, json
import numpy as np, cv2
from cor_basica import auto
from cor_avancada import pipeline_completo
from janelas import aplicar_janelas, trackear

def salvar(path, im, *a):
    ok, buf = cv2.imencode('.' + path.rsplit('.', 1)[1], im, *a); buf.tofile(path)

def ler(path):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


src, t, saida = sys.argv[1], float(sys.argv[2]), sys.argv[3]
W, H = 960, 540
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf",
                      f"scale={W}:{H},format=rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
code = np.frombuffer(raw, "<u2").reshape(H, W, 3) / 65535.0
salvar(saida + "_00_log.png", (code[..., ::-1] * 255).astype(np.uint8))
p = auto(src, max(t - 1, 0), 2.0, externa=True)
print("auto:", json.dumps(p))
flat = code.reshape(-1, 3)
var = {
    "1_basico (como hoje)": dict(p),
    "2_+ color slice": dict(p, slice={"verde": {"sat": 0.85, "dens": 0.08, "matiz": -6},
                                      "amarelo": {"sat": 0.9, "dens": 0.06}, "azul": {"sat": 1.08, "dens": 0.05}}),
}
var["3_+ pelicula 50%"] = dict(var["2_+ color slice"], pelicula=0.5)
var["5_two-strip"] = dict(p, two_strip={"forca": 1.0, "matiz": 8, "sat": 1.1})
imgs = {}
for k, q in var.items():
    imgs[k] = pipeline_completo(flat, q).reshape(H, W, 3)
imgs["4_+ janelas (olho)"] = aplicar_janelas(imgs["3_+ pelicula 50%"].copy(), [
    {"elipse": dict(cx=0.5, cy=0.52, rx=0.55, ry=0.6, difusao=0.6, inverter=True), "ajuste": dict(gama=-0.18)},
    {"elipse": dict(cx=0.5, cy=0.0, rx=0.8, ry=0.3, difusao=0.7), "ajuste": dict(altas=-0.25)},
])
ordem = ["1_basico (como hoje)", "2_+ color slice", "3_+ pelicula 50%", "4_+ janelas (olho)", "5_two-strip"]
for k in ordem:
    im = (np.clip(imgs[k], 0, 1)[..., ::-1] * 255).astype(np.uint8).copy()
    cv2.putText(im, k, (18, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(im, k, (18, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
    salvar(f"{saida}_{k.split('_')[0]}.png", im)
    imgs[k] = im
log = ler(saida + "_00_log.png"); cv2.putText(log, "0_LOG bruto", (18, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
grade = np.vstack([np.hstack([log, imgs[ordem[0]]]), np.hstack([imgs[ordem[1]], imgs[ordem[2]]]),
                   np.hstack([imgs[ordem[3]], imgs[ordem[4]]])])
salvar(saida + "_COMPARATIVO.jpg", grade, [cv2.IMWRITE_JPEG_QUALITY, 92])
tr = trackear(src, t, 3.0, (0.5, 0.5, 0.15, 0.2))
print("tracking 3s:", len(tr), "quadros; centro inicio", np.round(tr[0][:2], 3), "fim", np.round(tr[-1][:2], 3))
