"""Correção de cor em LOG seguindo o método do guia (GUIA_CORRECAO_DE_COR_LOG.md).

Árvore (equivalente aos nós do DaVinci), tudo dentro de uma LUT 3D por plano:
  CST IN  : Canon Log 3 -> linear (+ Cinema Gamut -> Rec.709, opcional)
  EXP     : exposição em stops (só se precisar)
  BALANCE : tira dominante (medido em neutros) + temperatura criativa
  SAT     : saturação subtrativa (cor ganha densidade e escurece), com proteção de pele
  CST OUT : revelação fílmica (curva tipo filme, preto/branco suaves)
  LOOK    : "print" quente estilo Fuji (altas quentes, sombras levemente frias, verdes oliva, céu ciano)
Máscaras: LUTs irmãs com +/- stops aplicadas por máscara (maskedmerge) -> mesmo efeito de nó paralelo com janela.
Textura (glow Soft Light), CURVA final e grão ficam no montar.py, depois da LUT.
"""
import numpy as np

# ---------- CST IN ----------
def clog3_to_lin(x):
    x = np.asarray(x, dtype=np.float64)
    return np.where(
        x < 0.097465473, -(np.power(10, (0.12783901 - x) / 0.36726845) - 1) / 14.98325,
        np.where(x <= 0.15277891, (x - 0.12512219) / 1.9754798,
                 (np.power(10, (x - 0.12240537) / 0.36726845) - 1) / 14.98325))


def _rgb2xyz(prim, white=(0.3127, 0.3290)):
    P = np.array([[x / y, 1, (1 - x - y) / y] for x, y in prim]).T
    W = np.array([white[0] / white[1], 1, (1 - white[0] - white[1]) / white[1]])
    S = np.linalg.solve(P, W)
    return P * S


CINEMA_GAMUT = [(0.74, 0.27), (0.17, 1.14), (0.08, -0.10)]
REC709 = [(0.64, 0.33), (0.30, 0.60), (0.15, 0.06)]
M_CG_709 = np.linalg.inv(_rgb2xyz(REC709)) @ _rgb2xyz(CINEMA_GAMUT)
LUMA = np.array([0.2126, 0.7152, 0.0722])


def _hue(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360


def _filmic(x):
    """Revelação tipo filme (curva ACES ajustada): toe macio, ombro longo, branco sem estourar."""
    x = np.maximum(x, 0)
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


def pipeline(rgb, p):
    """rgb: valores de código C-Log3 (0..1). p: dicionário de parâmetros do plano."""
    # CST IN (arquivo marcado como "pc", mas o sinal está em nível de vídeo 64-940)
    if p.get("legal", True):
        rgb = (np.asarray(rgb) * 1023 - 64) / 876
    lin = clog3_to_lin(rgb)
    if p.get("gamut", 0) > 0:
        conv = lin @ M_CG_709.T
        lin = lin + p["gamut"] * (conv - lin)
    # EXP
    lin = lin * (2.0 ** p.get("exp", 0.0))
    # QUALIFIER de luminância: recupera só as altas luzes (fundo estourado), sem mexer nos médios/pele
    ra = p.get("recupera_altas", 0.0)
    if ra:
        Yq = np.maximum(lin @ LUMA, 1e-6)[..., None]
        joelho = p.get("joelho", 0.45)  # a partir daqui (linear) começa a seleção, com borda suave
        sel = np.clip(np.log2(Yq / joelho) / 1.5, 0, 1) ** 1.5  # 0 nos médios -> 1 nas altas
        lin = lin * (2.0 ** (-ra * sel))  # até -ra stops nas áreas mais claras
    # BALANCE (ganhos em linear: tira dominante + temperatura/tint criativos)
    g = np.array(p.get("wb", [1, 1, 1]), dtype=np.float64)
    temp, tint = p.get("temp", 0.0), p.get("tint", 0.0)  # temp>0 aquece; tint>0 magenta
    g = g * np.array([1 + temp, 1 - tint * 0.5, 1 - temp])
    lin = lin * g
    # SAT subtrativa (no linear), protegendo pele
    Y = (lin @ LUMA)[..., None]
    chroma = lin - Y
    hue = _hue(lin)
    pele = np.exp(-((hue - 30) / 22) ** 2)[..., None]
    s = p.get("sat", 1.2)
    s_eff = 1 + (s - 1) * (1 - p.get("protege_pele", 0.6) * pele)
    lin = Y + chroma * s_eff
    mag = np.linalg.norm(chroma, axis=-1, keepdims=True) / np.maximum(Y, 1e-4)
    densidade = p.get("densidade", 0.12)
    if s > 1:  # densidade só quando a saturação sobe (saturação subtrativa)
        lin = lin * (1 - densidade * np.clip(mag, 0, 1.5) / 1.5 * np.clip((s_eff - 1) / (s - 1), 0, 1))
    lin = np.maximum(lin, 0)
    # CST OUT: revelação fílmica + gama de tela
    disp = _filmic(lin * p.get("filme_exp", 0.75))
    disp = np.power(disp, 1 / 2.2)
    # LOOK "print quente"
    L = (disp @ LUMA)[..., None]
    sh = np.clip((0.45 - L) / 0.45, 0, 1)
    hi = np.clip((L - 0.5) / 0.5, 0, 1)
    k = p.get("look", 1.0)
    disp = disp + k * (sh * np.array([-0.012, 0.004, 0.014]) + hi * np.array([0.030, 0.012, -0.022]))
    # verdes -> oliva, céu -> ciano leve (separação de cores)
    hue = _hue(disp)[..., None]
    verde = np.exp(-((hue - 120) / 35) ** 2)
    azul = np.exp(-((hue - 215) / 30) ** 2)
    disp = disp + k * (verde * np.array([0.010, -0.004, -0.010]) * 1.0 + azul * np.array([-0.012, 0.004, 0.006]))
    # CURVA: contraste final (S em luminância, preserva matiz) — o único ajuste "generoso"
    c = p.get("curva", 0.0)
    if c:
        L = np.clip(disp @ LUMA, 1e-4, 1)[..., None]
        piv = p.get("pivo", 0.45)
        Lc = np.where(L < piv, piv * (L / piv) ** (1 + c), 1 - (1 - piv) * ((1 - L) / (1 - piv)) ** (1 + c * 0.8))
        disp = disp * (Lc / L)
    # preto de filme levemente denso, branco com rolloff
    disp = 0.010 + np.clip(disp, 0, 1) * 0.975
    return np.clip(disp, 0, 1)


def gerar_lut(path, p, n=49):
    r = np.linspace(0, 1, n)
    B, G, R = np.meshgrid(r, r, r, indexing="ij")
    rgb = np.stack([R, G, B], -1).reshape(-1, 3)
    out = pipeline(rgb, p)
    with open(path, "w") as fh:
        fh.write(f"LUT_3D_SIZE {n}\n")
        np.savetxt(fh, out, fmt="%.6f")


def medir(src, t_in, dur, w=480, h=270):
    """Lê o trecho (LOG) e mede: exposição média (stops vs. cinza 18%) e balanço em neutros."""
    import subprocess
    px = []
    for k in range(5):
        t = t_in + dur * (k + 0.5) / 5
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf",
                              f"scale={w}:{h},format=rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
        if len(raw) == w * h * 6:
            px.append(np.frombuffer(raw, "<u2").reshape(-1, 3) / 65535.0)
    px = np.concatenate(px)
    lin = clog3_to_lin((px * 1023 - 64) / 876)
    Y = lin @ LUMA
    ok = (Y > 0.002) & (Y < 8)
    media = np.exp(np.mean(np.log(Y[ok] + 1e-6)))  # média geométrica (como o olho)
    p98 = np.percentile(Y[ok], 98)
    # alvo: média ~0.22 (cena de sol pode ser clara) e altas luzes cabendo no ombro do filme
    exp_media = np.log2(0.22 / media)
    exp_altas = np.log2(4.0 / p98)
    stops = float(-min(exp_media, exp_altas))  # quanto a cena está "acima" do alvo
    mx, mn = lin.max(1), lin.min(1)
    neutro = ((mx - mn) / np.maximum(mx, 1e-6) < 0.18) & (Y > 0.08) & (Y < 2)
    ref = lin[neutro] if neutro.sum() > 300 else lin[ok]
    m = ref.mean(0)
    wb = np.clip(m[1] / m, 0.9, 1.1)
    return stops, wb.tolist(), float(neutro.mean())
