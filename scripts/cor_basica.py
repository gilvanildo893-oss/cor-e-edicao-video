"""Correção simples: LUT técnica (Canon Log 3 / Cinema Gamut -> Rec.709) + correção básica.

LUTs técnicas (sem look criativo):
  "709"    : BT.709 padrão (OETF 709 com joelho suave) -> mais contraste, para cenas de pouca latitude
  "widedr" : Wide DR (compressão de altas até ~800%) -> segura céu/janela, para cenas de alto contraste
Escolha por cena: mede quanto da imagem passa do branco no 709; se muita coisa estoura, usa Wide DR.

Correção básica (como no Lumetri/Lightroom), nesta ordem:
  exposição (stops, antes da LUT) -> pretos -> brancos -> sombras -> realces
"""
import subprocess
import numpy as np
from cor_log import clog3_to_lin, M_CG_709, LUMA


def _oetf709(L):
    L = np.maximum(L, 0)
    return np.where(L < 0.018, 4.5 * L, 1.099 * np.power(L, 0.45) - 0.099)


def lut_tecnica(lin, nome):
    if nome == "widedr":
        Lw = 8.0
        Y = np.maximum(lin @ LUMA, 1e-8)[..., None]
        Yc = Y * (1 + Y / Lw ** 2) / (1 + Y)          # compressão de altas (preserva matiz)
        return np.clip(_oetf709(lin * (Yc / Y)), 0, 1)
    V = _oetf709(lin)                                  # 709 padrão, com joelho a partir de 80%
    k = 0.8
    return np.clip(np.where(V > k, k + (1 - k) * (1 - np.exp(-(V - k) / (1 - k))), V), 0, 1)


def para_linear(code, p):
    if p.get("fonte") == "709":                        # celular / câmera em Rec.709 (sem LOG): só desfaz a gama 709
        V = np.clip(np.asarray(code), 0, 1)
        lin = np.where(V < 0.081, V / 4.5, np.power((V + 0.099) / 1.099, 1 / 0.45))
    else:
        x = (np.asarray(code) * 1023 - 64) / 876      # sinal em nível de vídeo
        lin = clog3_to_lin(x) @ M_CG_709.T             # Cinema Gamut -> Rec.709
    lin = np.maximum(lin, 0) * (2.0 ** p.get("exp", 0.0))
    lin = lin * np.array(p.get("wb", [1, 1, 1]))
    r = p.get("recupera", 0.0)
    if r:  # compressão só das altas luzes (antes da LUT): céu, parede branca, caixa ao sol
        Y = np.maximum(lin @ LUMA, 1e-8)[..., None]
        sel = np.clip(np.log2(Y / p.get("joelho", 0.5)) / 2.5, 0, 1) ** 1.2
        lin = lin * (2.0 ** (-r * sel))
    return lin


def basico(v, p):
    """Pretos, brancos, sombras, realces (valores de tela 0..1, aplicados na luminância, preservando a cor)."""
    Y = np.clip(v @ LUMA, 1e-5, 1)[..., None]
    b, w = p.get("pretos", 0.0), p.get("brancos", 1.0)
    y = np.clip((Y - b) / max(w - b, 0.2), 0, 1)
    s, h = p.get("sombras", 0.0), p.get("realces", 0.0)
    y = y + s * 4 * y * (1 - y) ** 2 * 0.5               # sombras: + abre / - fecha (age nos tons baixos)
    if h >= 0:
        y = y + h * 4 * y ** 2 * (1 - y) * 0.5           # realces +: clareia os tons altos
    else:                                                # realces -: ombro que traz o branco para baixo e devolve textura
        t = np.clip((y - 0.45) / 0.55, 0, 1)
        y = y * (1 + h * 0.6 * t * t * (3 - 2 * t))
    bc = p.get("branco_clip")
    if bc:  # céu que a CÂMERA já estourou: leva o teto achatado (cinza) a um branco limpo com ombro suave
        de, para, k = bc["de"], bc.get("para", 0.90), bc.get("joelho", 0.40)
        t = np.clip((y - k) / max(de - k, 1e-3), 0, 1)
        croma = (v.max(-1) - v.min(-1))[..., None] / np.maximum(Y, 0.05)
        u = np.clip((croma - 0.10) / 0.20, 0, 1)
        neutro = 1 - u * u * (3 - 2 * u)                 # só céu/nuvem/branco: pele e colete ao sol NÃO sobem
        y = y + (para - de) * t * t * (3 - 2 * t) * neutro  # derivada zero no joelho e no teto: sem quebra de tom
    c = p.get("contraste", 0.0)
    if c:  # curva em S suave em torno de 0,45 (pontas 0 e 1 fixas)
        y = np.clip(y + c * (y - p.get("pivo", 0.45)) * 4 * y * (1 - y), 0, 1)
    y = np.clip(y, 0, 1)
    # muda a luz sem inflar a saturação: parte multiplicativa (mantém cor nos altos) + parte aditiva (não satura ao abrir sombras)
    r = y / Y
    k = np.clip(r, 0, 1)  # quando escurece: multiplica; quando clareia: soma
    out = np.where(r <= 1, v * r, v + (y - Y))
    sat = p.get("saturacao", 1.0)
    if sat != 1.0:
        out = y + (out - y) * sat
    vs = p.get("verde_seco", 0.0)
    if vs:  # vegetação seca: tira a cor dos verdes (matiz ~55-170, que no Log->709 sai verde-amarelado)
        r, g, b = out[..., 0], out[..., 1], out[..., 2]
        hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
        croma = out.max(-1) - out.min(-1)
        w_hue = np.clip((hue - 44) / 14, 0, 1) * np.clip((175 - hue) / 25, 0, 1)
        t = np.clip((croma - 0.30) / 0.18, 0, 1)
        protege = t * t * (3 - 2 * t)          # cores muito puras e claras (colete amarelo) ficam intactas
        w = (w_hue * (1 - protege))[..., None] * vs
        ch = out - y
        seco = y + ch * 0.45 + np.array([0.018, 0.006, -0.018]) * np.clip(croma[..., None] * 3, 0, 1)
        out = out * (1 - w) + seco * w
    # se algum canal passar de 1, puxa para o branco sem mudar o matiz de forma brusca
    m = out.max(-1, keepdims=True)
    out = np.where(m > 1, y + (out - y) / np.maximum(m - y, 1e-5) * (1 - y), out)
    return np.clip(out, 0, 1)


def pipeline(code, p):
    return basico(lut_tecnica(para_linear(code, p), p.get("lut", "709")), p)


def gerar_lut(path, p, n=49):
    r = np.linspace(0, 1, n)
    B, G, R = np.meshgrid(r, r, r, indexing="ij")
    out = pipeline(np.stack([R, G, B], -1).reshape(-1, 3), p)
    with open(path, "w") as fh:
        fh.write(f"LUT_3D_SIZE {n}\n")
        np.savetxt(fh, out, fmt="%.6f")


def amostras(src, t_in, dur, w=480, h=270, k=5):
    px = []
    for i in range(k):
        t = t_in + dur * (i + 0.5) / k
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf",
                              f"scale={w}:{h},format=rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
        if len(raw) == w * h * 6:
            px.append(np.frombuffer(raw, "<u2").reshape(-1, 3) / 65535.0)
    return np.concatenate(px)


def proteger_altas(code, p, alvo=0.46, teto=0.92, limite=0.003):
    """Cena externa: Wide DR + compressão de altas e realce negativo (até o máximo) para nada passar de `teto`,
    reajustando a exposição para os médios ficarem na mesma luz das outras cenas."""
    base = dict(p, lut="widedr", brancos=max(p.get("brancos", 1), 0.98))
    melhor = None
    for r in np.arange(0, 3.01, 0.25):
        for h in (0.0, -0.2, -0.35, -0.5):
            q = dict(base, recupera=round(float(r), 2), realces=h)
            for _ in range(6):  # médios no alvo
                med = float(np.median(pipeline(code, q) @ LUMA))
                q["exp"] = round(float(np.clip(q["exp"] + np.log2(alvo / max(med, 1e-3)) * 0.8, -5.0, 2.0)), 2)
            V = pipeline(code, q) @ LUMA
            e = float((V > teto).mean())
            if melhor is None or e < melhor[1]:
                melhor = (q, e)
            if e <= limite:
                return q, e
    return melhor


def auto(src, t_in, dur, alvo=0.42, externa=False, fonte="clog3"):
    """Analisa o trecho e decide LUT + correção básica. Retorna o dicionário de parâmetros."""
    code = amostras(src, t_in, dur)
    lin = para_linear(code, {"fonte": fonte})
    Y = lin @ LUMA
    ok = (Y > 1e-4)
    # balanço: tira dominante medindo neutros (suave, limitado)
    mx, mn = lin.max(1), lin.min(1)
    neutro = ((mx - mn) / np.maximum(mx, 1e-6) < 0.15) & (Y > 0.05) & (Y < 1.5)
    ref = lin[neutro].mean(0) if neutro.sum() > 500 else lin[ok].mean(0)
    wb = np.clip(ref[1] / ref, 0.92, 1.08)
    p = {"wb": wb.tolist(), "fonte": fonte}
    # exposição: leva a mediana da luminância (no 709) ao alvo
    exp = 0.0
    for _ in range(12):
        V = lut_tecnica(lin * wb * 2 ** exp, "709") @ LUMA
        med = np.median(V)
        exp += float(np.clip(np.log2(alvo / max(med, 1e-3)) * 0.9, -1, 1))
    exp = float(np.clip(exp, -4.5, 2.0))
    p["exp"] = round(exp, 2)
    # escolha da LUT: quanto passa do branco no 709?
    V709 = lut_tecnica(lin * wb * 2 ** exp, "709") @ LUMA
    estouro = float((V709 > 0.97).mean())
    p["lut"] = "widedr" if estouro > 0.04 else "709"
    if p["lut"] == "widedr":  # Wide DR é mais escura nos médios: reequilibra a exposição
        for _ in range(8):
            V = lut_tecnica(lin * wb * 2 ** p["exp"], "widedr") @ LUMA
            p["exp"] = round(float(np.clip(p["exp"] + np.log2(alvo / max(np.median(V), 1e-3)) * 0.8, -4.5, 2.0)), 2)
    V = lut_tecnica(lin * wb * 2 ** p["exp"], p["lut"]) @ LUMA
    # pretos e brancos: ocupa a faixa sem esmagar
    p1, p995 = np.percentile(V, 1), np.percentile(V, 99.5)
    p["pretos"] = round(float(np.clip(p1 - 0.025, 0, 0.10)), 3)
    p["brancos"] = round(float(np.clip(p995 + 0.02, 0.80, 1.0)), 3)
    # sombras: abre um pouco se o terço de baixo está fechado; realces: recupera se as altas estão chapadas
    q10, q90 = np.percentile(V, 10), np.percentile(V, 90)
    p["sombras"] = round(float(np.clip((0.16 - q10) * 2.0, -0.2, 0.35)), 2)
    p["realces"] = round(float(np.clip((0.80 - q90) * 1.5, -0.45, 0.15)), 2)
    p["estouro709"] = round(estouro, 3)
    if externa:
        p, e = proteger_altas(code, p, alvo=alvo - 0.02)
        p["estouro_final"] = round(e, 4)
    detectar_clip(code, p)
    return p


def detectar_clip(code, p, minimo=0.01):
    """Se a câmera estourou (código LOG no teto ~0,92), o céu vira um platô. Mede onde o platô cai na
    tela e, se ficou abaixo de ~0,88 (cinza sem textura), liga o `branco_clip` para levá-lo a ~0,90."""
    q = {k: v for k, v in p.items() if k != "branco_clip"}
    teto_cod = float(np.percentile(code.min(-1), 99.5))
    if teto_cod < 0.88:                               # C-Log3 só estoura perto de 0,92 de código
        return p
    no_teto = code.min(-1) >= teto_cod - 0.006
    if no_teto.mean() < minimo:
        return p
    nivel = float(np.median(pipeline(code[no_teto], q) @ LUMA))
    if nivel < 0.88:
        p["branco_clip"] = {"de": round(nivel, 3), "para": 0.90, "joelho": 0.40}
    return p
