import subprocess, sys, numpy as np
src = sys.argv[1]; pares = [tuple(map(float, p.split(":"))) for p in sys.argv[2:]]
SR = 22050
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
m = np.frombuffer(raw, np.float32); n, hop = 2048, 512
fr = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n)
S = np.log1p(np.abs(np.fft.rfft(fr, axis=1))[:, :512]).reshape(-1, 64, 8).mean(2); fps = SR / hop
f = lambda t: int(round(t * fps)); W = f(3)
base = np.mean((S[1:] - S[:-1]) ** 2)
for a, b in pares:
    ia, ib = f(a), f(b)
    antes = np.mean((S[ia - W:ia] - S[ib - W:ib]) ** 2); depois = np.mean((S[ia:ia + W] - S[ib:ib + W]) ** 2)
    ea = 20*np.log10(np.sqrt(np.mean(m[int((a-1)*SR):int(a*SR)]**2))); eb = 20*np.log10(np.sqrt(np.mean(m[int(b*SR):int((b+1)*SR)]**2)))
    print(f"{a:.3f}->{b:.3f} (L={a-b:.3f})  antes {antes:.3f}  depois {depois:.3f}  nível antes do salto {ea:.1f} dB / depois {eb:.1f} dB")
