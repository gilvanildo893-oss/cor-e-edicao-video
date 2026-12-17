"""Diagnóstico de cor de um conjunto de vídeos/quadros — base para decidir o estilo de cor.

Uso: python diagnostico_cor.py [--lut base.cube] video1.mp4 [video2.mp4 ...]
     (aceita também .jpg/.png). Com --lut, mede depois da LUT base (material LOG).

Para cada arquivo mede 5 quadros: brilho (p2/p50/p98), % estourado, % esmagado,
temperatura (r/g e b/g nos neutros), saturação média, % de tons pele/terra (não separa pele de chão seco — confira a pele com máscara no rosto), paleta dominante
(famílias de matiz) e nitidez. No fim imprime um resumo e sugestões de direção.
"""
import subprocess, sys, json, os
import numpy as np

W, H = 480, 270
args = sys.argv[1:]
lut = None
if args and args[0] == "--lut":
    lut, args = args[1], args[2:]


def quadros(src):
    vf = (f"lut3d='{lut.replace(chr(92), '/').replace(':', chr(92) + ':')}'," if lut else "") + f"scale={W}:{H},format=rgb24"
    if src.lower().endswith((".jpg", ".jpeg", ".png")):
        tempos = [None]
    else:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                 capture_output=True, text=True).stdout.strip() or 0)
        tempos = [d * p for p in (0.15, 0.3, 0.5, 0.7, 0.85)]
    for t in tempos:
        cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t:.2f}"] if t is not None else []) + ["-i", src, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"]
        b = subprocess.run(cmd, capture_output=True).stdout
        if len(b) == W * H * 3:
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255


FAM = [("vermelho/terra", 0, 20), ("laranja/pele/terra", 20, 45), ("amarelo", 45, 65), ("oliva/verde seco", 65, 100),
       ("verde", 100, 160), ("ciano/água", 160, 200), ("azul/céu", 200, 250), ("roxo/magenta", 250, 330), ("vermelho/terra", 330, 361)]


def medir(img):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = img.max(-1), img.min(-1)
    sat = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    neu = (sat < 0.25) & (Y > 0.2) & (Y < 0.85)
    cb, cr = -0.1146 * r - 0.3854 * g + 0.5 * b, 0.5 * r - 0.4542 * g - 0.0458 * b
    pele = (cr > 0.02) & (cr < 0.17) & (cb > -0.17) & (cb < 0.0) & (Y > 0.12) & (Y < 0.9) & (hue > 5) & (hue < 50)
    cor = sat > 0.15
    pal = {}
    for n, a, z in FAM:
        pal[n] = pal.get(n, 0) + float(((hue >= a) & (hue < z) & cor).mean())
    lap = np.abs(4 * Y[1:-1, 1:-1] - Y[:-2, 1:-1] - Y[2:, 1:-1] - Y[1:-1, :-2] - Y[1:-1, 2:]).mean()
    pY = Y[pele]
    return dict(p2=float(np.percentile(Y, 2)), p50=float(np.percentile(Y, 50)), p98=float(np.percentile(Y, 98)),
                estouro=float((mx > 0.97).mean()), esmagado=float((Y < 0.02).mean()),
                rg=float(r[neu].mean() / max(g[neu].mean(), 1e-3)) if neu.any() else 1.0,
                bg=float(b[neu].mean() / max(g[neu].mean(), 1e-3)) if neu.any() else 1.0,
                sat=float(sat.mean()), pele=float(pele.mean()),
                pele_luz=float(pY.mean()) if pY.size > 50 else None,
                pele_matiz=float(np.median(hue[pele])) if pY.size > 50 else None,
                nitidez=float(lap * 255), paleta=pal)


tudo = {}
for src in args:
    ms = list(map(medir, quadros(src)))
    if not ms:
        continue
    m = {k: float(np.mean([x[k] for x in ms if x[k] is not None])) if k not in ("paleta",) and any(x[k] is not None for x in ms) else None
         for k in ms[0] if k != "paleta"}
    m["paleta"] = {k: float(np.mean([x["paleta"][k] for x in ms])) for k in ms[0]["paleta"]}
    tudo[os.path.basename(src)] = m
    top = sorted(m["paleta"].items(), key=lambda kv: -kv[1])[:3]
    print(f"{os.path.basename(src):28s} meio {m['p50']:.2f}  preto {m['p2']:.2f}  branco {m['p98']:.2f}  estouro {m['estouro']*100:4.1f}%  "
          f"r/g {m['rg']:.2f} b/g {m['bg']:.2f}  sat {m['sat']:.2f}  pele/terra {m['pele']*100:4.1f}%"
          + (f" (luz {m['pele_luz']:.2f}, matiz {m['pele_matiz']:.0f}°)" if m['pele_luz'] else "")
          + f"  nitidez {m['nitidez']:.1f}  paleta: " + ", ".join(f"{k} {v*100:.0f}%" for k, v in top))

if not tudo:
    sys.exit("nada medido")
A = {k: np.array([v[k] for v in tudo.values() if v[k] is not None]) for k in ("p2", "p50", "p98", "estouro", "rg", "bg", "sat")}
pal = {k: float(np.mean([v["paleta"][k] for v in tudo.values()])) for k in next(iter(tudo.values()))["paleta"]}
print("\n=== RESUMO DO MATERIAL ===")
print(f"meio-tom {A['p50'].min():.2f}–{A['p50'].max():.2f} (dispersão {A['p50'].std():.2f})   r/g {A['rg'].min():.2f}–{A['rg'].max():.2f}   "
      f"b/g {A['bg'].min():.2f}–{A['bg'].max():.2f}   sat {A['sat'].min():.2f}–{A['sat'].max():.2f}")
print("paleta geral: " + ", ".join(f"{k} {v*100:.0f}%" for k, v in sorted(pal.items(), key=lambda kv: -kv[1])[:4]))
print("\n=== SINAIS PARA A DECISÃO ===")
if A["p50"].std() > 0.08 or (A["rg"].max() - A["rg"].min()) > 0.08 or (A["bg"].max() - A["bg"].min()) > 0.08:
    print("- Cenas muito diferentes entre si: IGUALAR antes de qualquer estilo (igualar_cenas/).")
if A["estouro"].mean() > 0.04:
    print("- Muito estouro (luz dura de sol): ombro suave nas altas; não tentar recuperar céu no teto; evitar look escuro/matte.")
if A["p2"].mean() > 0.08:
    print("- Pretos leitosos: puxar o preto (para ~0,03), senão a imagem fica lavada no celular.")
if pal.get("oliva/verde seco", 0) + pal.get("amarelo", 0) + pal.get("vermelho/terra", 0) + pal.get("laranja/pele/terra", 0) > 0.35:
    print("- Paleta quente/terrosa dominante (sertão): análogo quente natural; separar pelo azul do céu/água, não impor teal-orange.")
if pal.get("ciano/água", 0) + pal.get("azul/céu", 0) > 0.12:
    print("- Azul presente (céu/água/caixas): deixar como a cor mais viva se for o assunto do vídeo.")
if np.mean([v["pele"] for v in tudo.values()]) > 0.03:
    print("- Tons de pele/terra presentes (a medida NÃO separa pele de chão de terra): se há pessoas, a pele manda — matiz 20–25° medido com máscara SÓ no rosto, mesma pele em todas as cenas, rosto o ponto mais iluminado.")
if A["sat"].mean() < 0.18:
    print("- Material apagado: subir saturação com cuidado (subtrativa), proteger pele.")
elif A["sat"].mean() > 0.42:
    print("- Material muito saturado: conter (densidade), principalmente verde/amarelo.")
json.dump(tudo, open("diagnostico_cor.json", "w"), indent=1)
print("\n(detalhes em diagnostico_cor.json)")
