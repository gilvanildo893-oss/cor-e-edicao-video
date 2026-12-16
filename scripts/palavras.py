import sys, subprocess, json, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="pt", word_timestamps=True, vad_filter=False)
ws = []
for s in segs:
    for w in s.words:
        ws.append(dict(w=w.word.strip(), a=round(w.start,2), b=round(w.end,2)))
json.dump(ws, open(out,"w",encoding="utf-8"), ensure_ascii=False)
for w in ws: print(f"{w['a']:6.2f}-{w['b']:6.2f} {w['w']}")
