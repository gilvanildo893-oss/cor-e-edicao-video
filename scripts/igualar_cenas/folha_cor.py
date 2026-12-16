import subprocess, json, re, sys
from PIL import Image, ImageDraw
B = r"C:\Users\Givanildo\OneDrive - Amigos do Bem\CATIMBAU 2025 - Biblioteca de Mídia 2025 - Marketing Catimbau\11_NOVEMBRO26\225_PIPAS_POVOADO_SUSUARANA"
V = B + r"\VIDEOS"; R = B + r"\PROJECT\reels"
LUT = (R + r"\susuarana_base.cube").replace("\\", "/").replace(":", "\\:")
src = open(R + r"\montar_reels_v2.py", encoding="utf-8").read()
seg = re.findall(r'\("(\d+)", ([\d.]+), ([\d.]+),', src[src.index("SEG = ["):src.index("CARTELA =")])
F = json.load(open(R + r"\cor_filtros.json")) if sys.argv[2] == "1" else {}
ims = []
for c, s, d in seg:
    vf = f"lut3d='{LUT}'" + ("," + F[c] if c in F else "") + ",scale=384:216"
    p = sys.argv[1] + f"_{c}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(float(s) + float(d) / 2), "-i", f"{V}\\MVI_{c}.MP4", "-frames:v", "1", "-vf", vf, p])
    im = Image.open(p); ImageDraw.Draw(im).text((5, 5), c, fill=(255, 255, 0)); ims.append(im)
W = Image.new("RGB", (384 * 5, 216 * ((len(ims) + 4) // 5)))
for i, im in enumerate(ims): W.paste(im, ((i % 5) * 384, (i // 5) * 216))
W.save(sys.argv[1] + ".jpg")
