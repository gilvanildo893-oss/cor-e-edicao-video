"""Aplica um grade nó a nó (config do nos_grade.py) no TAKE INTEIRO, com janela seguindo a pessoa.

Uso: python render_grade.py <config.json> <saida.mp4> [largura=1280] [crf=18]
Na config, uma janela com "rastrear": true anda junto com o que estava embaixo dela no quadro "t"
(fluxo óptico para frente e para trás a partir de t). As outras janelas ficam fixas no quadro
(gradientes de céu/base) ou dependem da cor (qualificar).
"""
import sys, json, subprocess, numpy as np, cv2
from multiprocessing import Pool
sys.path.insert(0, __import__("os").path.dirname(__file__))
from cor_basica import pipeline, LUMA
from cor_avancada import color_slice, pelicula
from janelas import aplicar_janelas

CFG = None


def info(src):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_frames", "-of", "json", src],
                                  capture_output=True, text=True).stdout)["streams"][0]
    a, b = o["r_frame_rate"].split("/")
    return int(o["width"]), int(o["height"]), int(a) / int(b), o["r_frame_rate"], int(o["nb_frames"])


def cinzas(src, w=640):
    cap = cv2.VideoCapture(src); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        h = int(f.shape[0] * w / f.shape[1])
        fr.append(cv2.cvtColor(cv2.resize(f, (w, h)), cv2.COLOR_BGR2GRAY))
    return fr


def _passo(a, b, pts):
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None, winSize=(25, 25), maxLevel=4)
    bom = st.ravel() == 1
    p0, p1 = pts[bom].reshape(-1, 2), nxt[bom].reshape(-1, 2)
    return p0, p1


def rastrear(fr, i0, caixa):
    """caixa (cx, cy, rx, ry) em fração no quadro i0. Devolve [(cx, cy)] para todos os quadros."""
    h, w = fr[0].shape
    out = [None] * len(fr)
    out[i0] = (caixa[0], caixa[1])
    for passo in (1, -1):
        x, y = caixa[0] * w, caixa[1] * h
        i = i0; pts = None
        while 0 <= i + passo < len(fr):
            a, b = fr[i], fr[i + passo]
            if pts is None or len(pts) < 12:
                m = np.zeros_like(a)
                cv2.ellipse(m, (int(x), int(y)), (max(int(caixa[2] * w), 8), max(int(caixa[3] * h), 8)), 0, 0, 360, 255, -1)
                pts = cv2.goodFeaturesToTrack(a, 300, 0.01, 5, mask=m)
            if pts is not None:
                p0, p1 = _passo(a, b, pts)
                if len(p0) >= 4:
                    d = np.median(p1 - p0, axis=0)
                    x, y = x + d[0], y + d[1]
                    pts = p1.reshape(-1, 1, 2)
                else:
                    pts = None
            i += passo
            out[i] = (float(np.clip(x / w, 0, 1)), float(np.clip(y / h, 0, 1)))
    arr = np.array(out)
    k = 9   # suaviza: janela não treme
    pad = np.pad(arr, ((k // 2, k // 2), (0, 0)), mode="edge")
    arr = np.stack([np.convolve(pad[:, j], np.ones(k) / k, mode="valid") for j in range(2)], 1)
    return arr


def rastrear_cabeca(src, i0, caixa, alvo, W=640, H=360):
    """Rastreador MIL (OpenCV) numa caixa grande (cabeça inteira, x0,y0,w,h em fração) — não escorrega
    para camisa/braço como o fluxo óptico de pontos. Devolve o centro da janela (alvo) seguindo a caixa."""
    cap = cv2.VideoCapture(src); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.resize(f, (W, H)))
    i0 = min(i0, len(fr) - 1)
    box = (int(caixa[0] * W), int(caixa[1] * H), int(caixa[2] * W), int(caixa[3] * H))
    cen = [None] * len(fr); cen[i0] = (box[0] + box[2] / 2, box[1] + box[3] / 2)
    for passo in (1, -1):
        tr = cv2.TrackerMIL_create(); tr.init(fr[i0], box); i = i0
        while 0 <= i + passo < len(fr):
            i += passo; ok, b = tr.update(fr[i])
            cen[i] = (b[0] + b[2] / 2, b[1] + b[3] / 2) if ok else cen[i - passo]
    arr = np.array(cen) / [W, H]
    arr = arr + (np.array(alvo) - arr[i0])
    k = 9
    pad = np.pad(arr, ((k // 2, k // 2), (0, 0)), mode="edge")
    return np.stack([np.convolve(pad[:, j], np.ones(k) / k, mode="valid") for j in range(2)], 1)


def placa_ceu(c, OW, OH):
    """Céu de verdade de outro take (mesmo dia/lugar) para trocar o céu que a câmera estourou.
    c = {"src", "t", "y0", "y1" (faixa limpa de céu no quadro fonte), "escala", "blur", "exp", "sat"}.
    Devolve placa RGB (display) maior que o quadro, para poder andar com a câmera."""
    from cor_basica import auto
    src, t = c["src"], float(c["t"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "format=rgb48le",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    w0, h0 = info(src)[:2]
    code = np.frombuffer(raw, "<u2").reshape(h0, w0, 3) / 65535.0
    p = auto(src, max(t - 1, 0), 2.0, externa=True)
    v = pipeline(code.reshape(-1, 3), p).reshape(h0, w0, 3)
    v = v[int(c["y0"] * h0):int(c["y1"] * h0)]
    PW, PH = int(OW * c.get("escala", 1.3)), int(OH * c.get("escala", 1.3))
    k = max(PW / v.shape[1], PH / v.shape[0])
    v = cv2.resize(v.astype(np.float32), (int(v.shape[1] * k) + 1, int(v.shape[0] * k) + 1), interpolation=cv2.INTER_CUBIC)
    y = (v.shape[0] - PH) // 2; x = (v.shape[1] - PW) // 2
    v = v[y:y + PH, x:x + PW]
    if c.get("espelhar_v"): v = v[::-1]
    b = c.get("blur", 0) * OW / 1280
    if b: v = cv2.GaussianBlur(v, (0, 0), b)
    v = v * 2.0 ** c.get("exp", 0.0)
    Y = (v @ LUMA)[..., None]; v = Y + (v - Y) * c.get("sat", 1.0)
    if c.get("cor"):   # tira o rosado das nuvens, deixa o céu no tom do grade
        k = np.array(c["cor"], np.float32); v = v * (k / (k @ LUMA))
    g = c.get("clarear_base", 0.0)   # céu clareia perto do horizonte (embaixo), como o de verdade
    if g:
        r = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
        v = v + (1 - v) * g * r * r
    return np.clip(v, 0, 1).astype(np.float32)


def movimento(src, W=640, H=360):
    """Deslocamento acumulado da câmera por quadro (correlação de fase), em fração do quadro."""
    cap = cv2.VideoCapture(src); prev = None; acc = np.zeros(2); out = []
    win = None
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (W, H)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if win is None: win = cv2.createHanningWindow((W, H), cv2.CV_32F)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g, win)
            acc = acc + [dx / W, dy / H]
        out.append(acc.copy()); prev = g
    a = np.array(out)
    k = 7
    pad = np.pad(a, ((k // 2, k // 2), (0, 0)), mode="edge")
    return np.stack([np.convolve(pad[:, j], np.ones(k) / k, mode="valid") for j in range(2)], 1)


def compor_ceu(v, code, placa, desloc, c):
    """Troca só o que a câmera estourou (código no teto do LOG) pelo céu da placa."""
    H, W = v.shape[:2]
    lo, hi = c.get("matte", [0.86, 0.918])
    t = np.clip((code.min(-1) - lo) / (hi - lo), 0, 1).astype(np.float32)
    m = t * t * (3 - 2 * t)
    # só o céu: manchas estouradas que encostam no alto do quadro (espuma da água/reflexo ficam de fora)
    n, lab = cv2.connectedComponents((m > 0.5).astype(np.uint8), connectivity=8)
    topo = np.unique(lab[0][lab[0] > 0])
    ok = np.isin(lab, topo).astype(np.uint8)
    ok = cv2.dilate(ok, np.ones((7, 7), np.uint8)).astype(np.float32)
    m = m * ok
    d = c.get("expandir", 0)   # >0 engole o fio branco (brilho do estouro) em volta do cabelo e da borda
    if d:
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1)))
    m = cv2.GaussianBlur(m, (0, 0), 1.5 * W / 1280)[..., None]
    PH, PW = placa.shape[:2]
    par = c.get("parallax", 0.6)
    x = int(np.clip((PW - W) / 2 - desloc[0] * W * par, 0, PW - W))
    y = int(np.clip((PH - H) / 2 - desloc[1] * H * par, 0, PH - H))
    ceu = placa[y:y + H, x:x + W]
    out = v * (1 - m) + ceu * m
    lw = c.get("luz_borda", 0.0)   # light wrap: a luz do céu "abraça" o contorno, como numa contraluz de verdade
    if lw:
        s = 12 * W / 1280
        mb = cv2.GaussianBlur(m[..., 0], (0, 0), s)[..., None]
        borda = np.clip(mb - m, 0, 1) * lw
        cb = cv2.GaussianBlur(ceu, (0, 0), s)
        out = out + (np.maximum(out, cb) - out) * borda   # só clareia (tela), nunca escurece o menino
    return out


def grade(args):
    code, pos = args[0], args[1]
    desloc = args[2] if len(args) > 2 else (0.0, 0.0)
    C = CFG
    H, W = code.shape[:2]
    v = pipeline(code.reshape(-1, 3), dict(C["p_auto"], **C["n1"])).reshape(H, W, 3)
    jan = []
    for j in C["n2"]:
        j = dict(j)
        if j.get("rastrear") and pos is not None:
            j["elipse"] = dict(j["elipse"], cx=pos[0], cy=pos[1])
        j.pop("rastrear", None); j.pop("caixa", None)
        jan.append(j)
    v = aplicar_janelas(v, jan)
    v = np.clip(v * np.array(C["n3"]), 0, 1)
    Y = (v @ LUMA)[..., None]; v = np.clip(Y + (v - Y) * C["n4"]["sat"], 0, 1)
    v = color_slice(v, C["n4"]["slice"])
    v = pelicula(v, C["n5"])
    if PLACA is not None:
        v = compor_ceu(v, code, PLACA, desloc, C["ceu"])
    return (np.clip(v, 0, 1) * 65535 + 0.5).astype("<u2").tobytes()


PLACA = None


def init(c, placa=None):
    global CFG, PLACA
    CFG = c; PLACA = placa


if __name__ == "__main__":
    C = json.load(open(sys.argv[1], encoding="utf-8"))
    saida = sys.argv[2]
    OW = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
    crf = sys.argv[4] if len(sys.argv) > 4 else "18"
    src = C["src"]
    w, h, fps, fps_s, n = info(src)
    OH = int(round(h * OW / w / 2) * 2)

    trilha = None
    ir = [k for k, j in enumerate(C["n2"]) if j.get("rastrear")]
    if ir:
        e = C["n2"][ir[0]]["elipse"]
        i0 = int(round(float(C["t"]) * fps))
        cx = C["n2"][ir[0]].get("caixa")
        if cx:   # caixa da cabeça inteira -> rastreador MIL (recomendado)
            trilha = rastrear_cabeca(src, i0, cx, (e["cx"], e["cy"]))
        else:
            fr = cinzas(src)
            trilha = rastrear(fr, min(i0, len(fr) - 1), (e["cx"], e["cy"], e["rx"], e["ry"]))
        np.save(saida + ".trilha.npy", trilha)
        print("trilha do rosto pronta:", len(trilha), "quadros", flush=True)

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={OW}:{OH}:flags=lanczos,format=rgb48le",
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{OW}x{OH}",
                            "-r", fps_s, "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a:0?",
                            "-c:v", "libx264", "-preset", "slow", "-crf", crf, "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida],
                           stdin=subprocess.PIPE)
    tam = OW * OH * 3 * 2

    def quadros():
        i = 0
        while True:
            b = dec.stdout.read(tam)
            if len(b) < tam: break
            code = np.frombuffer(b, "<u2").reshape(OH, OW, 3) / 65535.0
            pos = tuple(trilha[min(i, len(trilha) - 1)]) if trilha is not None else None
            mv = tuple(mov[min(i, len(mov) - 1)]) if mov is not None else (0.0, 0.0)
            yield code, pos, mv
            i += 1

    placa = mov = None
    if C.get("ceu"):
        placa = placa_ceu(C["ceu"], OW, OH)
        mov = movimento(src)
        print("céu pronto", placa.shape, flush=True)

    with Pool(6, initializer=init, initargs=(C, placa)) as pool:
        for k, out in enumerate(pool.imap(grade, quadros(), chunksize=2)):
            enc.stdin.write(out)
            if k % 48 == 0:
                print(f"quadro {k}/{n}", flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print("pronto:", saida)
