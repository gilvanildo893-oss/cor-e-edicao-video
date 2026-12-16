"""Janelas (power windows) para guiar o olho + tracking — o que não cabe numa LUT.

Janela = elipse suave (centro, raios, ângulo, difusão), opcionalmente invertida.
Ajuste dentro da janela: exposição (stops), gama (médios), ganho de altas, saturação.
Tracking: acompanha a área com fluxo óptico (Lucas-Kanade em pontos bons dentro da caixa),
mediana do deslocamento e da escala -> a janela anda junto com a câmera/pessoa. Sem modelo externo.

Para vídeo: `mascara_video()` grava um vídeo de máscara em cinza (já com o tracking) para o ffmpeg
usar com maskedmerge entre a versão normal e a versão ajustada da cena.
"""
import subprocess
import numpy as np
import cv2
from cor_basica import LUMA


def elipse(w, h, cx, cy, rx, ry, ang=0.0, difusao=0.35, inverter=False):
    """Máscara 0..1. cx,cy,rx,ry em fração da largura/altura. difusao = fração do raio que é borda suave."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx * w, yy - cy * h
    a = np.radians(ang)
    u = (dx * np.cos(a) + dy * np.sin(a)) / (rx * w)
    v = (-dx * np.sin(a) + dy * np.cos(a)) / (ry * h)
    d = np.sqrt(u * u + v * v)
    t = np.clip((1 - d) / max(difusao, 1e-3), 0, 1)
    m = t * t * (3 - 2 * t)
    return 1 - m if inverter else m


def ajustar(v, exp=0.0, gama=0.0, altas=0.0, sat=1.0, pele_altas=0.0, cor=None, contraste=0.0):
    """Ajuste da janela em valores de tela. gama<0 escurece médios (vinheta do Marcelo), altas<0 segura céu."""
    Y = np.clip(v @ LUMA, 1e-5, 1)[..., None]
    y = Y * 2.0 ** exp
    if gama:
        y = np.power(np.clip(y, 0, 1), 1 - gama)          # gama -0.2 -> médios descem, preto e branco ficam
    if altas:
        t = np.clip((y - 0.5) / 0.5, 0, 1)
        y = y * (1 + altas * t * t)
    out = v * (y / Y)
    if pele_altas:  # brilho de sol na testa/nariz: devolve cor de pele ao ponto quase branco (como "skin highlight")
        ref = np.array([1.20, 0.96, 0.78]); ref = ref / (ref @ LUMA)
        # pele estourada na câmera: o vermelho trava primeiro e, ao baixar a luz, o brilho fica ciano/esverdeado.
        # O peso vem da luz ORIGINAL (antes do ajuste), para pegar a mancha inteira.
        yo = np.clip(out @ LUMA, 0, 1)[..., None]
        t = np.clip((Y - 0.50) / 0.30, 0, 1)
        w = pele_altas * t * t * (3 - 2 * t)
        out = out * (1 - w) + np.clip(yo * ref, 0, 1) * w
    if sat != 1:
        yy = out @ LUMA
        out = yy[..., None] + (out - yy[..., None]) * sat
    if cor is not None:   # tinta (ganho RGB) mantendo a luz: céu aço/frio, sombra fria etc.
        k = np.array(cor, float); k = k / (k @ LUMA)
        out = out * k
    if contraste:         # contraste local em volta do meio da própria janela (água com mais brilho e corpo)
        yy = np.clip(out @ LUMA, 1e-5, 1)[..., None]
        piv = float(np.median(yy))
        yn = np.clip(piv + (yy - piv) * (1 + contraste), 0, 1)
        out = out * (yn / yy)
    return np.clip(out, 0, 1)


def gradiente(w, h, y0, y1, x0=None, x1=None):
    """Filtro graduado (como o ND de topo/base do DaVinci): 1 em y0 -> 0 em y1 (fração da altura).
    Com x0/x1 vira gradiente horizontal. Transição smoothstep."""
    if x0 is not None:
        p = np.linspace(0, 1, w, dtype=np.float32)[None, :].repeat(h, 0); a, b = x0, x1
    else:
        p = np.linspace(0, 1, h, dtype=np.float32)[:, None].repeat(w, 1); a, b = y0, y1
    t = np.clip((p - a) / (b - a), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def mascara(w, h, j, v=None):
    """Forma da janela: elipse, gradiente, e opcionalmente só onde a luz/croma pedem (qualificador, como o HSL do DaVinci)."""
    m = elipse(w, h, **j["elipse"]) if "elipse" in j else gradiente(w, h, **j["gradiente"])
    q = j.get("qualificar")
    if q and v is not None:
        Y = v @ LUMA
        lo, hi = q.get("luma", [0, 1])
        t = np.clip((Y - lo) / max(q.get("suave", 0.08), 1e-3), 0, 1) * np.clip((hi - Y) / max(q.get("suave", 0.08), 1e-3), 0, 1)
        if "croma_max" in q:
            c = v.max(-1) - v.min(-1)
            t = t * np.clip((q["croma_max"] - c) / 0.05, 0, 1)
        if "sem_quente" in q:   # tira pele/camisa vermelha/mangueira (matiz 330..50 com cor): a janela fica só na água
            c = v.max(-1) - v.min(-1)
            r, g, b = v[..., 0], v[..., 1], v[..., 2]
            hh = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
            quente = ((hh > 330) | (hh < 50)) & (c > 0.04)
            t = t * (1 - q["sem_quente"] * quente * np.clip((c - 0.04) / 0.06, 0, 1))
        m = m * t
    return m


def aplicar_janelas(v, janelas):
    """janelas = [{"elipse"|"gradiente": {...}, "qualificar": {...}?, "ajuste": {...}}, ...] em sequência (nós em série)."""
    h, w = v.shape[:2]
    for j in janelas:
        m = mascara(w, h, j, v)[..., None]
        v = v * (1 - m) + ajustar(v, **j["ajuste"]) * m
    return v


def _frames(src, t_in, dur, w=640, fps=None):
    cap = cv2.VideoCapture(src)
    f = fps or cap.get(cv2.CAP_PROP_FPS)
    cap.set(cv2.CAP_PROP_POS_MSEC, t_in * 1000)
    n = int(round(dur * f))
    for _ in range(n):
        ok, fr = cap.read()
        if not ok:
            break
        h = int(fr.shape[0] * w / fr.shape[1])
        yield cv2.cvtColor(cv2.resize(fr, (w, h)), cv2.COLOR_BGR2GRAY)
    cap.release()


def trackear(src, t_in, dur, caixa):
    """caixa = (cx, cy, rx, ry) em fração no 1º quadro. Retorna lista por quadro de (cx, cy, escala)."""
    it = _frames(src, t_in, dur)
    prev = next(it)
    h, w = prev.shape
    cx, cy, rx, ry = caixa
    mask = np.zeros_like(prev)
    cv2.ellipse(mask, (int(cx * w), int(cy * h)), (max(int(rx * w), 8), max(int(ry * h), 8)), 0, 0, 360, 255, -1)
    pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 6, mask=mask)
    trilha = [(cx, cy, 1.0)]
    x, y, s = cx * w, cy * h, 1.0
    for fr in it:
        if pts is None or len(pts) < 8:   # perdeu: procura pontos de novo em volta da última posição
            mask[:] = 0
            cv2.ellipse(mask, (int(x), int(y)), (max(int(rx * w * s), 8), max(int(ry * h * s), 8)), 0, 0, 360, 255, -1)
            pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 6, mask=mask)
        if pts is None:
            trilha.append((x / w, y / h, s)); prev = fr; continue
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, fr, pts, None, winSize=(21, 21), maxLevel=3)
        bom = st.ravel() == 1
        a, b = pts[bom].reshape(-1, 2), nxt[bom].reshape(-1, 2)
        if len(a) >= 4:
            d = np.median(b - a, axis=0)
            ca, cb = a.mean(0), b.mean(0)
            ra = np.median(np.linalg.norm(a - ca, axis=1)); rb = np.median(np.linalg.norm(b - cb, axis=1))
            x, y = x + d[0], y + d[1]
            s *= float(np.clip(rb / max(ra, 1e-3), 0.97, 1.03))
            pts = b.reshape(-1, 1, 2)
        trilha.append((x / w, y / h, s))
        prev = fr
    # suaviza (média móvel de 5) para a janela não tremer
    arr = np.array(trilha)
    k = 5
    if len(arr) > k:
        pad = np.pad(arr, ((k // 2, k // 2), (0, 0)), mode="edge")
        arr = np.stack([np.convolve(pad[:, i], np.ones(k) / k, mode="valid") for i in range(3)], 1)
    return [tuple(r) for r in arr]


def mascara_video(saida, w, h, fps, janela, trilha):
    """Grava vídeo de máscara (gray, FFV1 sem perda) com a elipse seguindo a trilha."""
    e = dict(janela)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}",
                          "-r", str(fps), "-i", "-", "-c:v", "ffv1", saida], stdin=subprocess.PIPE)
    for cx, cy, s in trilha:
        e.update(cx=cx, cy=cy, rx=janela["rx"] * s, ry=janela["ry"] * s)
        p.stdin.write((elipse(w, h, **e) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    return saida
