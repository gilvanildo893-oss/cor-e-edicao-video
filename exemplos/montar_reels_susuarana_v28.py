import subprocess, os, json, hashlib, numpy as np
B = r"C:\Users\Givanildo\OneDrive - Amigos do Bem\CATIMBAU 2025 - Biblioteca de Mídia 2025 - Marketing Catimbau\11_NOVEMBRO26\225_PIPAS_POVOADO_SUSUARANA"
V = B + r"\VIDEOS"; R = B + r"\PROJECT\reels"; TMP = R + r"\_seg2"
os.makedirs(TMP, exist_ok=True)
LUT = (R + r"\susuarana_base.cube").replace("\\", "/").replace(":", "\\:")
LOGO = r"C:\Users\Givanildo\OneDrive - Amigos do Bem\Cartela_Finai_Redes (2)\LOGO_ADB_2025-01.png"
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
FPS = "24000/1001"; SR = 48000
SX = R + "\\sfx\\"; TR = R + "\\trilhas\\"

# (clip, inicio, dur, zoom/seg, ganho_audio_camera, letreiro)
SEG = [
    # gancho
    ("1961", 86.17, 3.0, 0.05, 0, None),
    # saída do CT -> estrada -> chegada (ação, sem fala)
    ("1876", 8.35, 2.3, 0.03, 0, None),    # chave girando na ignição
    ("1869", 6.25, 2.0, 0.02, 0, None),    # pipa saindo do CT
    ("1870", 3.50, 1.6, 0.03, 0, None),    # estrada
    ("1874", 3.00, 1.6, 0.03, 0, None),    # motorista de lado
    ("1881", 5.00, 1.8, 0.03, 0, None),    # visão do motorista, já no povoado
    ("1871", 22.25, 1.3, 0.02, 0, None),   # dois pipas subindo a ladeira
    ("1872", 9.20, 1.4, 0.03, 0, None),    # um pipa, mais fechado
    # José (voz por cima, sem aparecer)
    ("1964", 7.75, 3.0, 0.02, 0, None),
    ("1949", 3.00, 1.6, 0.03, 0, None),
    ("1950", 10.40, 1.5, 0.03, 0, None),   # roda passando de frente
    ("1883", 14.00, 1.5, 0.02, 0, None),   # pipa chegando na casa do José
    ("1884", 2.00, 2.5, 0.02, 0.35, None),
    # mãe
    ("1899", 170.16, 1.6, 0.05, 0, None),
    ("1901", 2.75, 4.5, 0.02, 0, None),    # máscara nas pessoas
    ("1958", 24.50, 2.5, 0.02, 0, None),  # máscara nas pessoas
    # virada
    ("1909", 2.25, 2.5, 0.02, 0, None),
    ("1948", 11.20, 3.24, 0.02, 0, None),   # menino de costas olhando o pipa (cena B)
]
CARTELA = 0.0

def run(a): subprocess.run(a, check=True)
LIFT = {"1901": "0/0 0.15/0.27 0.45/0.6 1/1", "1958": "0/0 0.2/0.27 0.5/0.58 1/1"}

partes = []
for i, (c, s, d, z, g, txt) in enumerate(SEG):
    COR = json.load(open(R + r"\cor_filtros.json")) if os.path.exists(R + r"\cor_filtros.json") else {}
    hc = hashlib.md5(COR.get(c, '').encode()).hexdigest()[:6]
    out = f"{TMP}\\c{c}_{s}_{d}{'_t2' if txt else ''}{'_m1' if c in LIFT else ''}_{hc}.mp4"
    if not os.path.exists(out):
        zz = f"zoompan=z='{1.25 if c=="1872" else 1}+{z}*on/24':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS}"
        vf = f"lut3d='{LUT}'" + ("," + COR[c] if c in COR else "") + f",scale=3840:2160:flags=bicubic,{zz}"
        if txt:
            t1, t2 = txt.split("|")
            def dt(texto, size, y0, t0):
                # sobe 40 px com desaceleração + fade, sem faixa; sombra suave para leitura
                ease = f"(1-pow(1-min(1,max(0,(t-{t0})/0.45)),3))"
                return (f",drawtext=fontfile='{FONT}':text='{texto}':fontcolor=white:fontsize={size}:"
                        f"shadowcolor=black@0.55:shadowx=3:shadowy=3:"
                        f"x=110:y='{y0}+40*(1-{ease})':alpha='min(1,max(0,(t-{t0})/0.35))'")
            vf += dt(t1, 78, "h-260", 0.25) + dt(t2, 46, "h-160", 0.6)
        mpath = f"{R}\\mask_{c}.png"
        if c in LIFT and os.path.exists(mpath):
            fc = (f"[0]{vf},split[a][b];[b]curves=all='{LIFT[c]}'[br];[1]format=gray,scale=1920:1080[m];"
                  f"[br][m]alphamerge[o];[a][o]overlay=format=auto,format=yuv420p")
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", f"{V}\\MVI_{c}.MP4",
                 "-loop", "1", "-i", mpath, "-filter_complex", fc, "-t", str(d), "-an", "-c:v", "libx264",
                 "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
        else:
          run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", f"{V}\\MVI_{c}.MP4",
             "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
    partes.append(out); print("seg", i, flush=True)

out = f"{TMP}\\s99.mp4"
if not os.path.exists(out):
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s=1920x1080:r={FPS}:d={CARTELA}",
         "-i", LOGO, "-filter_complex", "[1]scale=-1:420[l];[0][l]overlay=(W-w)/2:(H-h)/2,fade=in:0:12",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
with open(TMP + r"\lista.txt", "w", encoding="utf-8") as f:
    for p in partes: f.write(f"file '{p}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", TMP + r"\lista.txt",
     "-map", "0:v:0", "-c", "copy", TMP + r"\video.mp4"])

# ---------------- áudio ----------------
def ld(path, s=0, d=None, af=None):
    a = ["ffmpeg", "-v", "error", "-ss", str(s)]
    if d: a += ["-t", str(d)]
    a += ["-i", path] + (["-af", af] if af else []) + [ "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()

tl = [0.0]
for sg in SEG: tl.append(tl[-1] + sg[2])
TOT = tl[-1] + CARTELA; N = int(TOT * SR)
fala, amb, sfx, mus = (np.zeros((N, 2), np.float32) for _ in range(4))

def put(buf, x, t, g=1.0, fi=0.05, fo=0.1, curva="lin"):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    x = x[: max(0, N - i)] * g; n = len(x)
    if n == 0 or i >= N: return
    e = np.ones(n, np.float32)
    a, b = min(int(fi * SR), n), min(int(fo * SR), n)
    f = (lambda u: np.sin(u * np.pi / 2)) if curva == "pot" else (lambda u: u)
    if a: e[:a] = f(np.linspace(0, 1, a))
    if b: e[-b:] = np.minimum(e[-b:], f(np.linspace(1, 0, b)))
    buf[i:i + n] += x * e[:, None]

def nrm(x, db):
    return x * (10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9))

T = lambda c: tl[[sg[0] for sg in SEG].index(c)]
# falas
put(fala, nrm(ld(f"{V}\\MVI_1961.MP4", 86.17, 2.7, "highpass=f=80,afftdn=nf=-35:nr=5,equalizer=f=3000:t=q:w=1.2:g=2.5"), -15), tl[0], 1, 0.06, 0.1)   # gancho sem ruído de fundo
put(fala, nrm(ld(f"{V}\\MVI_1890.MP4", 8.50, 6.5), -16), T("1964") + 0.2, 1, 0.05, 0.12)
put(amb, nrm(ld(f"{V}\\MVI_1876.MP4", 8.35, 2.2), -24), T("1876"), 1, 0.1, 0.3)
put(fala, nrm(ld(f"{V}\\MVI_1899.MP4", 170.26, 1.40), -18), T("1899") + 0.1, 1, 0.03, 0.08)   # "Mas o mais difícil é a água."
put(fala, nrm(ld(f"{V}\\MVI_1899.MP4", 173.80, 2.35), -18), T("1901") + 0.1, 1, 0.03, 0.12)  # "Porque quando não tem um arroz, tem o feijão. Quando tem o feijão, tem o arroz."
put(fala, nrm(ld(f"{V}\\MVI_1891.MP4", 15.25, 1.25), -17), T("1958") + 0.8, 1, 0.03, 0.1)
for k, (c, s, d, z, g, txt) in enumerate(SEG):
    if g > 0: put(amb, nrm(ld(f"{V}\\MVI_{c}.MP4", s, d), -26), tl[k], g, 0.15, 0.2)

# caminhão na viagem
put(sfx, nrm(ld(SX + "1625.mp3"), -22), T("1876") + 0.0, 1, 0.01, 0.15)   # chave
put(sfx, nrm(ld(SX + "1623.mp3", 0, 1.8), -15), T("1876") + 0.35, 1, 0.02, 0.35)    # motor ligando, só ~1 s
put(sfx, nrm(ld(SX + "1597.mp3", 2, 2.6), -21), T("1869") - 0.2, 1, 0.25, 0.4)    # pipa saindo do CT
put(sfx, nrm(ld(SX + "1597.mp3", 8, 3.5), -27), T("1870") - 0.4, 1, 0.3, 0.6)
put(sfx, nrm(ld(SX + "1601.mp3", 4, 4.5), -31), T("1871"), 1, 0.3, 0.6)
# povoado seco sob a fala do José
put(sfx, nrm(ld(SX + "1153.mp3", 5, T("1884") - T("1964") + 1), -36), T("1964"), 1, 0.5, 0.8)
put(sfx, nrm(ld(SX + "2414.mp3", 5, T("1884") - T("1964") + 1), -40), T("1964"), 1, 0.5, 0.8)
put(sfx, nrm(ld(SX + "1597.mp3", 20, 2.5), -33), T("1949"), 1, 0.3, 0.5)
put(sfx, nrm(ld(SX + "1625.mp3"), -26), T("1883") - 0.3, 1, 0.01, 0.2)
# água
AGUA = "highpass=f=80,equalizer=f=4500:t=q:w=1:g=3"   # som natural, só realça o brilho da água
put(amb, nrm(ld(f"{V}\\MVI_1901.MP4", 2.75, 4.5, AGUA), -19), T("1901"), 1, 0.2, 0.3)   # água real caindo na caixa
put(amb, nrm(ld(f"{V}\\MVI_1904.MP4", 2.75, 2.6, AGUA), -17), T("1958"), 1, 0.3, 0.6)
put(amb, nrm(ld(f"{V}\\MVI_1901.MP4", 8.0, tl[-1] - T("1909") + 0.3, AGUA), -23), T("1909"), 1, 0.4, 1.0)   # água natural na virada
put(fala, nrm(ld(f"{V}\\MVI_1908.MP4", 18.90, 0.55), -16), T("1909") + 0.30, 1, 0.02, 0.08)   # menino: "Obrigado"
put(fala, nrm(ld(f"{V}\\MVI_1908.MP4", 20.62, 0.62), -16), T("1909") + 1.10, 1, 0.03, 0.10)   # menino: "Obrigado" (sem o "O quê?" da voluntária)

def no_corte(arq, t, db, maxd=1.6):
    x = ld(SX + arq)
    env = np.abs(x).mean(1)
    p = int(np.argmax(np.convolve(env, np.ones(480) / 480, "same")))
    a = max(0, p - int(maxd * 0.7 * SR)); b = min(len(x), p + int(maxd * 0.3 * SR))
    put(sfx, nrm(x[a:b], db), t - (p - a) / SR, 1, 0.05, 0.15)
no_corte("2623.mp3", T("1869"), -25)
no_corte("1486.mp3", T("1881"), -30)
no_corte("1491.mp3", T("1964"), -28)
no_corte("1492.mp3", T("1899"), -30)
no_corte("3024.mp3", T("1958"), -31)
no_corte("2918.mp3", T("1909"), -29)

# trilhas encadeadas (cross-fade de potência igual)
X = 1.2
put(mus, nrm(ld(TR + "52.mp3", 4, T("1876") + X), -28), 0, 1, 0.8, X, "pot")                                   # gancho
put(mus, nrm(ld(TR + "676.mp3", 10, T("1964") - T("1876") + 2 * X), -23), T("1876") - X / 2, 1, X, X, "pot")  # viagem: ação
put(mus, nrm(ld(TR + "52.mp3", 30, T("1958") - T("1964") + 2 * X), -27), T("1964") - X / 2, 1, X, X, "pot")   # falas: piano
put(mus, nrm(ld(TR + "31.mp3", 72, TOT - T("1958") + X), -21), T("1958") - X / 2, 1, X, 1.5, "pot")          # final animado

env = np.sqrt(np.convolve((fala ** 2).mean(1), np.ones(4800) / 4800, "same"))
duck = np.convolve(np.where(env > 0.01, 0.35, 1.0), np.ones(9600) / 9600, "same").astype(np.float32)
i0, i1 = int((T("1876") + 0.3) * SR), int((T("1876") + 2.3) * SR)
duck[i0:i1] = np.minimum(duck[i0:i1], 0.45)
i0, i1 = int(T("1901") * SR), int((T("1958") + 2.5) * SR)
duck[i0:i1] = np.minimum(duck[i0:i1], 0.45)
duck = np.convolve(duck, np.ones(4800) / 4800, "same").astype(np.float32)
# água/ambiente abaixa enquanto alguém fala e volta quando a fala termina
duck_amb = np.convolve(np.where(env > 0.01, 0.35, 1.0), np.ones(9600) / 9600, "same").astype(np.float32)
mix = fala + amb * duck_amb[:, None] + sfx + mus * duck[:, None]
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
nf = int(1.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]
mix.astype(np.float32).tofile(TMP + r"\mix.f32")
final = B + r"\RENDER\SUSUARANA_REELS_previa_v28.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", TMP + r"\video.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "2",
     "-i", TMP + r"\mix.f32", "-map", "0:v:0", "-map", "1:a:0", "-dn", "-map_metadata", "-1",
     "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-profile:a", "aac_low",
     "-ar", "44100", "-b:a", "192k", "-movflags", "+faststart", "-shortest", final])
print("OK", final, round(TOT, 2))
