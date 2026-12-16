# Iguala todas as cenas a um padrão de cor só, de forma suave:
# 1) brilho: curva só na luminância (R,G,B escalados juntos => não muda matiz nem satura à toa)
# 2) balanço de branco: correção pequena (no máx. ±5%) para o mesmo neutro levemente quente
# 3) saturação: aproxima cada cena da média, sem apagar cor de colete/caixa d'água
import json, numpy as np, os
from scipy.interpolate import PchipInterpolator
R = r"C:\Users\Givanildo\OneDrive - Amigos do Bem\CATIMBAU 2025 - Biblioteca de Mídia 2025 - Marketing Catimbau\11_NOVEMBRO26\225_PIPAS_POVOADO_SUSUARANA\PROJECT\reels"
ALVO = dict(p2=0.03, p98=0.93, rg=1.00, bg=0.92, sat=0.31)
MEIO = {"1876": 0.30, "1874": 0.40, "1950": 0.34}
MEIO_EXT = 0.62
antes = json.load(open(R + r"\cor_antes.json"))
N = 33
g = np.linspace(0, 1, N)
b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")            # .cube: R varia mais rápido
RGB = np.stack([r_, g_, b_], -1).reshape(-1, 3)
F = {}
for c, m in antes.items():
    t50 = MEIO.get(c, MEIO_EXT)
    xs, ys = [0.0], [0.0]
    if m["p2"] > 0.04: xs.append(m["p2"]); ys.append(m["p2"] - 0.6 * (m["p2"] - ALVO["p2"]))
    xs.append(m["p50"]); ys.append(m["p50"] + 0.8 * (t50 - m["p50"]))
    if m["p98"] > m["p50"] + 0.05: xs.append(m["p98"]); ys.append(ALVO["p98"])
    xs.append(1.0); ys.append(1.0)
    k = [0] + [i for i in range(1, len(xs)) if xs[i] > xs[i - 1] + 0.02 and ys[i] > ys[i - 1]]
    curva = PchipInterpolator(np.array(xs)[k], np.array(ys)[k])
    Y = RGB @ [0.2126, 0.7152, 0.0722]
    Yn = np.clip(curva(Y), 0, 1)
    out = RGB * (Yn / np.maximum(Y, 1e-4))[:, None]
    out[Y < 1e-4] = Yn[Y < 1e-4, None]
    gr = np.clip(1 + 0.7 * (ALVO["rg"] / m["rg"] - 1), 0.95, 1.05)
    gb = np.clip(1 + 0.7 * (ALVO["bg"] / m["bg"] - 1), 0.95, 1.05)
    out = out * [gr, 1.0, gb]
    s = float(np.clip((ALVO["sat"] / m["sat"]) ** 0.4, 0.85, 1.15))
    Y2 = out @ [0.2126, 0.7152, 0.0722]
    out = Y2[:, None] + s * (out - Y2[:, None])
    mx = out.max(1)                                          # fora da faixa: puxa para o cinza, não corta por canal
    over = mx > 1
    if over.any():
        t = (1 - Y2[over]) / np.maximum(mx[over] - Y2[over], 1e-6)
        out[over] = Y2[over, None] + np.clip(t, 0, 1)[:, None] * (out[over] - Y2[over, None])
    out = np.clip(out, 0, 1)
    p = R + f"\\luts_cena\\{c}.cube"
    with open(p, "w") as f:
        f.write(f"LUT_3D_SIZE {N}\n")
        for v in out: f.write(f"{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n")
    F[c] = "lut3d='" + p.replace("\\", "/").replace(":", "\\:") + "'"
    print(c, f"curva {list(zip(np.round(np.array(xs)[k],2), np.round(np.array(ys)[k],2)))} gr {gr:.3f} gb {gb:.3f} sat {s:.2f}")
json.dump(F, open(R + r"\cor_filtros.json", "w"), indent=1)
