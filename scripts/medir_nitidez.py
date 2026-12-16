"""Mede a nitidez (média do Laplaciano) de uma região, quadro a quadro, para achar
o momento exato em que algo entra em foco (ex.: o foco passa da criança para o caminhão).

Uso: python medir_nitidez.py video.mp4 inicio_s duracao_s [x0 y0 x1 y1]
Região em pixels de um quadro reduzido para 960x540 (padrão: quadro inteiro).
"""
import subprocess, sys
import numpy as np

src, ini, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
W, H = 960, 540
x0, y0, x1, y1 = (map(int, sys.argv[4:8]) if len(sys.argv) >= 8 else (0, 0, W, H))
fps = float(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
      "stream=r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()))
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", src,
                      "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
q = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
for i, f in enumerate(q):
    r = f[y0:y1, x0:x1]
    lap = np.abs(4 * r[1:-1, 1:-1] - r[:-2, 1:-1] - r[2:, 1:-1] - r[1:-1, :-2] - r[1:-1, 2:]).mean()
    print(f"{ini + i / fps:8.3f}s  quadro {i:4d}  nitidez {lap:6.2f}")
