"""Ferramentas de cor que faltavam (método Marcelo Sant'Anna), por cima do cor_basica.py.

Ordem (igual à árvore de nós dele), tudo em valores de tela Rec.709 0..1, DEPOIS da LUT técnica + básico:
  slice      : saturação + densidade POR COR (vermelho, pele, amarelo, verde, ciano, azul, magenta) — tipo aba Color Slice
  two_strip  : RGB mixer com azul = verde (paleta complementar) + giro de matiz para pôr a pele no lugar
  pelicula   : emulação de cópia de cinema (tipo Kodak 2383): curva em S, preto/branco de película,
               sombras levemente frias, altas quentes, vermelhos densos — com `forca` 0..1
Janelas (espaciais, não cabem em LUT) ficam em `janelas.py` (máscara elíptica suave + tracking).

Uso:
  from cor_avancada import pipeline_completo, gerar_lut_completo
  p = {...parâmetros do cor_basica..., "slice": {"verde": {"sat": 0.8, "dens": 0.1}}, "pelicula": 0.5}
"""
import numpy as np
from cor_basica import pipeline as pipeline_basico, LUMA

# centros de matiz (graus, no mesmo cálculo de matiz do cor_basica) e meia-largura da janela
VETORES = {
    "vermelho": (0, 35), "pele": (25, 18), "amarelo": (60, 35), "verde": (120, 45),
    "ciano": (180, 35), "azul": (240, 40), "magenta": (300, 35),
}


def _hue(v):
    r, g, b = v[..., 0], v[..., 1], v[..., 2]
    return (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360


def _peso(hue, centro, meia):
    d = np.abs((hue - centro + 180) % 360 - 180)
    t = np.clip(1 - d / meia, 0, 1)
    return t * t * (3 - 2 * t)


def color_slice(v, cfg):
    """cfg = {"verde": {"sat": 0.8, "dens": 0.1, "matiz": 0}, ...}
    sat  : multiplica o croma daquela cor (1 = igual)
    dens : densidade subtrativa (+ escurece a cor proporcional à pureza, como película; - clareia)
    matiz: gira aquela cor em graus (ex.: verde -8 puxa para o oliva)"""
    if not cfg:
        return v
    Y = (v @ LUMA)[..., None]
    ch = v - Y
    croma = v.max(-1) - v.min(-1)
    hue = _hue(v)
    pureza = np.clip(croma / 0.35, 0, 1)            # cinza não é afetado
    fator = np.ones_like(croma)
    dens = np.zeros_like(croma)
    giro = np.zeros_like(croma)
    for nome, ajuste in cfg.items():
        c, m = VETORES[nome]
        w = _peso(hue, c, m) * np.clip(croma / 0.04, 0, 1)
        fator += w * (ajuste.get("sat", 1.0) - 1)
        dens += w * ajuste.get("dens", 0.0)
        giro += w * ajuste.get("matiz", 0.0)
    if np.any(giro):
        ch = _gira(ch, giro)
    out = Y + ch * fator[..., None]
    out = out * (1 - dens * pureza)[..., None]          # saturação subtrativa: cor pura fica mais densa
    return np.clip(out, 0, 1)


def _gira(ch, graus):
    """Gira o vetor de cor em volta do eixo do cinza (preserva luminância aproximada)."""
    a = np.radians(graus)[..., None] if np.ndim(graus) else np.radians(graus)
    k = np.array([1, 1, 1]) / np.sqrt(3)
    cos, sin = np.cos(a), np.sin(a)
    return ch * cos + np.cross(k, ch) * sin + k * (ch @ k)[..., None] * (1 - cos)


def two_strip(v, forca=1.0, matiz=0.0, sat=1.0):
    """Azul passa a ser formado pelo verde (dois canais: vermelho e verde) -> paleta complementar.
    `matiz` gira a paleta (graus) para a pele voltar ao lugar; `sat` devolve cor (subtrativa)."""
    M = np.array([[1, 0, 0], [0, 1, 0], [0, forca, 1 - forca]])
    out = v @ M.T
    Y = (out @ LUMA)[..., None]
    ch = out - Y
    if matiz:
        ch = _gira(ch, np.full(out.shape[:-1], float(matiz)))
    out = Y + ch * sat
    return np.clip(out, 0, 1)


def pelicula(v, forca=0.5):
    """Emulação de cópia de cinema tipo Kodak 2383 (sem usar LUT de terceiros)."""
    if forca <= 0:
        return v
    x = np.clip(v, 0, 1)
    # 1) cross-talk de película: cores puras perdem um pouco de brilho e o ciano/azul puxa para o teal
    M = np.array([[0.92, 0.06, 0.02], [0.03, 0.93, 0.04], [0.01, 0.10, 0.89]])
    x = x @ M.T
    # 2) curva em S de cópia (toe e ombro), preto de película não chega a 0, branco rola antes do 1
    def curva(c):
        s = 1 / (1 + np.exp(-6.2 * (c - 0.46)))
        s0, s1 = 1 / (1 + np.exp(6.2 * 0.46)), 1 / (1 + np.exp(-6.2 * 0.54))
        return 0.018 + (s - s0) / (s1 - s0) * (0.955 - 0.018)
    Y = np.clip(x @ LUMA, 1e-5, 1)[..., None]
    Yc = curva(Y)
    x = x * (Yc / Y) * 0.6 + curva(x) * 0.4          # luminância + um pouco por canal (densidade de cor)
    # 3) split tone: sombras levemente teal, altas quentes (creme)
    sombra = np.clip(1 - Yc / 0.35, 0, 1)
    alta = np.clip((Yc - 0.55) / 0.4, 0, 1)
    x = x + sombra * np.array([-0.012, 0.004, 0.010]) + alta * np.array([0.018, 0.006, -0.020])
    # 4) vermelhos e laranjas mais densos (não mexe na pele: só cor bem pura)
    x = color_slice(np.clip(x, 0, 1), {"vermelho": {"sat": 1.04, "dens": 0.10}})
    return np.clip(v + (x - v) * forca, 0, 1)


def avancado(v, p):
    v = color_slice(v, p.get("slice"))
    ts = p.get("two_strip")
    if ts:
        v = two_strip(v, **ts)
    if p.get("pelicula"):
        v = pelicula(v, p["pelicula"])
    return v


def pipeline_completo(code, p):
    return avancado(pipeline_basico(code, p), p)


def gerar_lut_completo(path, p, n=49):
    r = np.linspace(0, 1, n)
    B, G, R = np.meshgrid(r, r, r, indexing="ij")
    out = pipeline_completo(np.stack([R, G, B], -1).reshape(-1, 3), p)
    with open(path, "w") as fh:
        fh.write(f"LUT_3D_SIZE {n}\n")
        np.savetxt(fh, out, fmt="%.6f")
