"""Perfil de cada trilha: andamento (BPM), arco de energia, brilho, modo (maior/menor aprox.) e presença de voz."""
import os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

pasta = sys.argv[1]
SR = 22050
model = WhisperModel("small", device="cpu", compute_type="int8")
NOTAS = ["Dó", "Dó#", "Ré", "Ré#", "Mi", "Fá", "Fá#", "Sol", "Sol#", "Lá", "Lá#", "Si"]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

for f in sorted(os.listdir(pasta)):
    if not f.endswith(".mp3"):
        continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(pasta, f), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    dur = len(x) / SR
    # energia em blocos de 5 s (dB)
    blk = 5 * SR
    rms = [20 * np.log10(np.sqrt(np.mean(x[i:i + blk] ** 2)) + 1e-9) for i in range(0, len(x) - blk // 2, blk)]
    arco = " ".join(f"{r:.0f}" for r in rms)
    # espectro por quadros
    n = 2048; hop = 512
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * win
    S = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    centroid = float(np.median((S * freqs).sum(1) / (S.sum(1) + 1e-9)))
    # andamento por autocorrelação do fluxo espectral
    flux = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(1)
    flux -= flux.mean()
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    fps = SR / hop
    lags = np.arange(len(ac)) / fps
    m = (lags > 60 / 180) & (lags < 60 / 50)
    bpm = 60 / lags[m][np.argmax(ac[m])]
    # tonalidade aproximada (cromagrama)
    chroma = np.zeros(12)
    sel = (freqs > 60) & (freqs < 2000)
    pc = (np.round(12 * np.log2(freqs[sel] / 261.63)) % 12).astype(int)
    energia = S[:, sel].sum(0)
    for k in range(12):
        chroma[k] = energia[pc == k].sum()
    best = max([(np.corrcoef(np.roll(MAJ, k), chroma)[0, 1], f"{NOTAS[k]} maior") for k in range(12)] +
               [(np.corrcoef(np.roll(MIN, k), chroma)[0, 1], f"{NOTAS[k]} menor") for k in range(12)])
    # voz?
    segs, info = model.transcribe(x[: SR * 60][::1].astype(np.float32) if SR == 16000 else
                                  np.interp(np.arange(0, min(len(x), 60 * SR), SR / 16000), np.arange(len(x)), x).astype(np.float32),
                                  vad_filter=True)
    texto = " ".join(s.text.strip() for s in segs)[:80]
    print(f"\n== {f}  {dur:.0f}s | ~{bpm:.0f} BPM | brilho {centroid:.0f} Hz | tom aprox. {best[1]}")
    print(f"   energia (dB a cada 5 s): {arco}")
    print(f"   voz detectada: {texto if texto else 'não (instrumental)'}")
