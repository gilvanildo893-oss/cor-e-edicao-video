"""Realce de cor localizado num logo que se move (ex.: nome Electrolux na caixa).

Uso: python realce_logo.py entrada.mp4 saida.mp4 t0 t1 x0,y0,x1,y1 [forca] [previa]
  t0,t1        trecho do vídeo (s) onde o logo aparece
  x0,y0,x1,y1  caixa do logo no primeiro quadro do trecho (pixels 1920x1080)
  forca        gama aplicada dentro da máscara (padrão 1.8: escurece cinza/azul, quase não mexe no branco)
O logo é seguido quadro a quadro por template matching; a máscara é um retângulo suavizado.
O áudio é copiado sem mudança. "previa" = CRF 20 veryfast; sem ela = CRF 8 slow (qualidade máxima).
"""
import subprocess, sys
import numpy as np, cv2

ent, sai, t0, t1, caixa = sys.argv[1:6]
t0, t1 = float(t0), float(t1)
x0, y0, x1, y1 = map(int, caixa.split(","))
forca = float(sys.argv[6]) if len(sys.argv) > 6 else 1.8
previa = "previa" in sys.argv[7:]
W, H, FPS = 1920, 1080, 24000 / 1001

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", ent, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24000/1001",
                        "-i", "-", "-i", ent, "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                        "-c:v", "libx264", "-crf", "20" if previa else "8", "-preset", "veryfast" if previa else "slow",
                        "-profile:v", "high", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        "-movflags", "+faststart", sai], stdin=subprocess.PIPE)

lut = np.clip(((np.arange(256) / 255.0) ** forca) * 255, 0, 255).astype(np.uint8)
tpl, pos, n = None, (x0, y0), 0
bw, bh = x1 - x0, y1 - y0
pad = 40
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    t = n / FPS
    if t0 <= t < t1:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if tpl is None:
            tpl = g[y0:y1, x0:x1].copy()
        else:  # procura perto da posição anterior
            sx0, sy0 = max(0, pos[0] - 120), max(0, pos[1] - 80)
            sx1, sy1 = min(W, pos[0] + bw + 120), min(H, pos[1] + bh + 80)
            r = cv2.matchTemplate(g[sy0:sy1, sx0:sx1], tpl, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if mv > 0.5:
                pos = (sx0 + ml[0], sy0 + ml[1])
        m = np.zeros((H, W), np.float32)
        cv2.rectangle(m, (pos[0] - pad // 2, pos[1] - pad // 2), (pos[0] + bw + pad // 2, pos[1] + bh + pad // 2), 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), pad / 2)
        # entra/sai suave nas pontas do trecho
        m *= min(1.0, (t - t0) / 0.15, (t1 - t) / 0.15)
        realce = cv2.LUT(f, lut)
        hsv = cv2.cvtColor(realce, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.4, 0, 255)
        realce = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        # protege o branco da caixa: só escurece o que já é mais escuro que o fundo (letras/ícone)
        lum = cv2.GaussianBlur(g.astype(np.float32) / 255.0, (0, 0), 1.0)
        k = np.clip((0.80 - lum) / 0.20, 0, 1)
        m = m * k
        f = (f * (1 - m[..., None]) + realce * m[..., None]).astype(np.uint8)
    enc.stdin.write(f.tobytes())
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("ok", sai, n, "quadros")
