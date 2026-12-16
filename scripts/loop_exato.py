"""Procura o salto a->b com 'a' e 'b' dentro de faixas fixas e monta a trilha.
uso: loop_exato.py arquivo inicio a_min a_max b_min b_max duracao crossfade saida.wav"""
import subprocess, sys, numpy as np
src = sys.argv[1]; t0, a0, a1, b0, b1, dur, xf = map(float, sys.argv[2:9]); out = sys.argv[9]
SR = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); m = x.mean(1)
n, hop = 2048, 256
S = np.log1p(np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n), axis=1))[:, :512]).reshape(-1, 64, 8).mean(2)
fps = SR / hop; f = lambda t: int(round(t * fps)); W = f(2.0)
res = []
for a in np.arange(a0, a1, 1 / fps):
    ia = f(a)
    for b in np.arange(b0, b1, 1 / fps):
        ib = f(b)
        res.append((np.mean((S[ia - W:ia] - S[ib - W:ib]) ** 2) + np.mean((S[ia:ia + W] - S[ib:ib + W]) ** 2), a, b))
res.sort()
for d, a, b in res[:3]: print(f"  candidato {a:.3f} -> {b:.3f}  erro {d:.3f}")
d, a, b = res[0]
sa, sb = int(a * SR), int(b * SR)
L = int(0.08 * SR); r = int(0.012 * SR); seg = m[sa - L:sa]
cs = [np.dot(seg, m[sb - L + k:sb + k]) / (np.linalg.norm(m[sb - L + k:sb + k]) + 1e-9) for k in range(-r, r + 1)]
sb += int(np.argmax(cs)) - r
print(f"ESCOLHIDO: toca de {t0}s até {sa / SR:.3f}s e volta para {sb / SR:.3f}s (repete {sa / SR - sb / SR:.3f}s)")
X = int(xf * SR); fade = np.sqrt(np.linspace(0, 1, X))[:, None]
y = x[int(t0 * SR):sa]; emendas = []
while len(y) < dur * SR:
    emendas.append(len(y) / SR)
    p = x[sb:sa]
    y = np.concatenate([y, x[sa:sa + X] * fade[::-1] + p[:X] * fade, p[X:]])
y = y[:int(dur * SR)]
y.astype(np.float32).tofile(out + ".raw")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", out + ".raw", "-c:a", "pcm_s24le", out], check=True)
import os; os.remove(out + ".raw")
print("emendas no arquivo (s):", [round(e, 2) for e in emendas])
