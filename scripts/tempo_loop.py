import subprocess, sys, numpy as np
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
SR = 22050
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
m = np.frombuffer(raw, np.float32)
n, hop = 1024, 128
fr = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n)
S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)))
on = np.maximum(np.diff(S, axis=0), 0).sum(1); fps = SR / hop
seg = on[int(t0 * fps):int(t1 * fps)]; seg = seg - seg.mean()
ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
lags = np.arange(len(ac)) / fps
res = []
for lo, hi in ((0.25, 1.1),):
    k = np.where((lags > lo) & (lags < hi))[0]
    for i in k[np.argsort(ac[k])[::-1][:6]]:
        y0, y1, y2 = ac[i - 1], ac[i], ac[i + 1]; p = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        res.append(((i + p) / fps, ac[i]))
for l, v in sorted(res, key=lambda r: -r[1])[:6]: print(f"período {l:.4f}s = {60 / l:.2f} BPM  força {v:.1f}")
# força em lags longos (compassos)
for L in np.arange(6, 17, 0.0078):
    pass
k = np.where((lags > 6) & (lags < t1 - t0 - 1))[0]
top = k[np.argsort(ac[k])[::-1][:8]]
print("melhores lags longos:", [round(lags[i], 3) for i in sorted(top)])
