"""Confere se algum corte de fala come palavra ou deixa a frase pela metade. Rodar ANTES de renderizar e de mandar.

Uso:  python conferir_falas.py falas.json [--modelo small|medium] [--margem 6]

falas.json = lista na ordem em que as falas entram no vídeo (tempos em segundos no arquivo de origem):
[{"nome": "gancho", "src": "C:/.../MVI_1961.MP4", "in": 86.17, "out": 88.87, "canal": "esq" (opcional),
  "aprovado": "motivo" (opcional: libera só os avisos de frase, nunca os de palavra/som)}]

Para cada fala transcreve uma janela maior que o corte e aponta:
  PALAVRA CORTADA     o corte cai dentro de uma palavra
  SOM NO CORTE        ainda há voz nos 30 ms do corte (sílaba comida), mesmo que o texto pareça certo
  FRASE SEM FIM       a frase continua depois do corte (mostra o que ficou de fora)
  FRASE SEM COMEÇO    a frase já tinha começado antes do corte
  SEM RESPIRO         menos de 0,12 s entre a última palavra e a saída
e sugere in/out na frase inteira, no vale de silêncio. Sai com código 1 se houver problema.

Limites: a pontuação vem do Whisper e pode errar; quem decide se a frase faz sentido é quem edita, lendo o texto.
"""
import json
import re
import subprocess
import sys

import numpy as np

SR, H = 16000, 160          # janelas de 10 ms
FIM = re.compile(r'[.!?…]["”\']?$')
ABERTA = {"e", "mas", "que", "porque", "pra", "para", "de", "da", "do", "com", "em", "a", "o", "as", "os", "um", "uma",
          "se", "quando", "então", "aí", "né", "por", "como", "no", "na", "ou", "pois"}


def audio(f, a, d, canal=None):
    af = ["-af", "pan=mono|c0=c0"] if canal == "esq" else []
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", f, "-map", "0:a:0",
                        *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if not r.stdout:
        raise RuntimeError(f"sem áudio em {f}: {r.stderr.decode(errors='ignore')[:200]}")
    return np.frombuffer(r.stdout, np.float32)


def nivel(x):
    n = len(x) // H
    return 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-7)


def vale(env, a, b):
    """tempo do ponto mais baixo (média de 30 ms) entre a e b"""
    i, j = max(0, int(a * 100)), min(len(env), int(b * 100) + 1)
    if j - i < 2:
        return (a + b) / 2
    s = np.convolve(env, np.ones(3) / 3, "same")[i:j]
    return (i + int(s.argmin())) / 100


def conferir(m, c, margem):
    ini = max(0.0, c["in"] - margem)
    x = audio(c["src"], ini, c["out"] - ini + margem, c.get("canal"))
    env = nivel(x)
    limiar = np.percentile(env, 10) + 0.45 * (np.percentile(env, 95) - np.percentile(env, 10))
    segs, _ = m.transcribe(x, language="pt", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    W = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    a, b = c["in"] - ini, c["out"] - ini
    dentro = [k for k, w in enumerate(W) if (w[1] + w[2]) / 2 > a and (w[1] + w[2]) / 2 < b]
    if not dentro:
        return ["NENHUMA PALAVRA no trecho"], "", "", None
    p, u = dentro[0], dentro[-1]
    erros = []
    for nome, t in (("entrada", a), ("saída", b)):
        som = env[max(0, int(t * 100) - 1):int(t * 100) + 2]
        # em fala corrida não existe silêncio: se o corte já está no ponto mais baixo por perto, está certo
        perto = np.convolve(env, np.ones(3) / 3, "same")[max(0, int(t * 100) - 20):int(t * 100) + 21]
        alto = len(som) and som.max() > limiar and som.mean() > perto.min() + 6
        for w in W:
            # o Whisper erra a borda: só acusa palavra cortada se houver voz no ponto do corte
            if w[1] + 0.06 < t < w[2] - 0.06 and alto:
                erros.append(f"PALAVRA CORTADA na {nome}: «{w[0]}»")
                break
        else:
            if alto:
                erros.append(f"SOM NO CORTE na {nome}: há voz no ponto exato do corte")
    # frase inteira
    p0 = p
    while p0 > 0 and not FIM.search(W[p0 - 1][0]) and W[p0][1] - W[p0 - 1][2] < 0.8:
        p0 -= 1
    u1 = u
    while u1 < len(W) - 1 and not FIM.search(W[u1][0]) and W[u1 + 1][1] - W[u1][2] < 0.8:
        u1 += 1
    if p0 < p:
        erros.append("FRASE SEM COMEÇO, ficou de fora: «" + " ".join(w[0] for w in W[p0:p]) + "»")
    limpa = re.sub(r"[^\wà-ú]", "", W[u][0].lower())
    if u1 > u:
        erros.append("FRASE SEM FIM, ficou de fora: «" + " ".join(w[0] for w in W[u + 1:u1 + 1]) + "»")
    elif limpa in ABERTA and not FIM.search(W[u][0]):
        erros.append(f"FRASE SEM FIM: termina em «{W[u][0]}»")
    if 0 <= b - W[u][2] < 0.12 and not any("saída" in e for e in erros):
        erros.append("SEM RESPIRO: saída a menos de 0,12 s da última palavra")
    antes = W[p0 - 1][2] if p0 else max(0, W[p0][1] - 0.5)
    depois = W[u1 + 1][1] if u1 + 1 < len(W) else min(len(env) / 100, W[u1][2] + 0.6)
    s_in = vale(env, max(antes, W[p0][1] - 0.35), W[p0][1] + 0.02)
    s_out = vale(env, W[u1][2] + 0.05, max(W[u1][2] + 0.08, min(depois, W[u1][2] + 0.45)))
    return (erros, " ".join(W[k][0] for k in dentro), " ".join(w[0] for w in W[p0:u1 + 1]),
            (round(ini + s_in, 2), round(ini + s_out, 2)))


def main():
    from faster_whisper import WhisperModel
    arg = sys.argv
    mod = arg[arg.index("--modelo") + 1] if "--modelo" in arg else "small"
    margem = float(arg[arg.index("--margem") + 1]) if "--margem" in arg else 6.0
    falas = json.load(open(arg[1], encoding="utf-8"))
    m = WhisperModel(mod, device="cpu", compute_type="int8", cpu_threads=6)
    ruins = 0
    for c in falas:
        e, t, inteira, sug = conferir(m, c, margem)
        if c.get("aprovado"):
            e = [x for x in e if not x.startswith("FRASE")]
        print(f"\n{'OK   ' if not e else 'ERRO '}{c['nome']}  {c['in']:.2f} -> {c['out']:.2f}\n   no vídeo: {t}")
        if e:
            ruins += 1
            print("   " + "\n   ".join(e))
            if sug:
                print(f"   frase inteira: {inteira}\n   usar: in {sug[0]}  out {sug[1]}  ({sug[1] - sug[0]:.2f} s)")
    print(f"\n{len(falas) - ruins} de {len(falas)} falas sem problema.")
    sys.exit(1 if ruins else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
