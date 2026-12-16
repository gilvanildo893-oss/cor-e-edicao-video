import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

fonts, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H = 1920, 1080


def spaced(draw, xy_center, text, font, fill, spacing):
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy_center[0] - total / 2
    for c, w in zip(text, widths):
        draw.text((x, xy_center[1]), c, font=font, fill=fill, anchor="lm")
        x += w + spacing


def titulo(nome, l1, l2):
    # escurecimento suave atrás do título (dá leitura sobre céu claro)
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(bg)
    db.ellipse((W * 0.18, H * 0.22, W * 0.82, H * 0.72), fill=(10, 6, 0, 120))
    bg = bg.filter(ImageFilter.GaussianBlur(140))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Medium.otf"), 68)
    f2 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Book.otf"), 28)
    for layer, col in ((sh, (0, 0, 0, 170)), (img, (255, 255, 255, 255))):
        d = ImageDraw.Draw(layer)
        spaced(d, (W / 2, H * 0.45), l1, f1, col, 5)
        spaced(d, (W / 2, H * 0.45 + 64), l2, f2, col, 6)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    Image.alpha_composite(Image.alpha_composite(bg, sh), img).save(os.path.join(out, nome))


titulo("titulo.png", "PRESTAÇÃO DE CONTAS ELECTROLUX", "20 DE NOVEMBRO DE 2026")


def cartela(nome, logo, l1, l2, site):
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(bg)
    db.ellipse((W * 0.12, H * 0.08, W * 0.88, H * 0.95), fill=(12, 6, 0, 135))
    bg = bg.filter(ImageFilter.GaussianBlur(160))
    lg = Image.open(logo).convert("RGBA")
    lg = lg.crop(lg.getbbox()).resize((270, 270), Image.LANCZOS)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lx, ly = (W - 270) // 2, int(H * 0.17)
    sh.paste((0, 0, 0, 150), (lx + 4, ly + 8), lg)
    img.alpha_composite(lg, (lx, ly))
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Bold.otf" if os.path.exists(os.path.join(fonts, "Metrisch-Bold.otf")) else "Metrisch-Medium.otf"), 54)
    f2 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Book.otf"), 30)
    for layer, col in ((sh, (0, 0, 0, 180)), (img, (255, 255, 255, 255))):
        d = ImageDraw.Draw(layer)
        spaced(d, (W / 2, H * 0.62), l1, f1, col, 3)
        spaced(d, (W / 2, H * 0.62 + 66), l2, f1, col, 3)
        spaced(d, (W / 2, H * 0.86), site, f2, col, 4)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    Image.alpha_composite(Image.alpha_composite(bg, sh), img).save(os.path.join(out, nome))


cartela("cartela_final.png", os.path.join(out, "ADB_COLOR.png"), "OBRIGADO AMIGOS DA ELECTROLUX",
        "POR NOS AJUDAR A TRANSFORMAR VIDAS", "amigosdobem.org")


def letreiro(nome, l1, l2):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Bold.otf"), 58)
    f2 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Book.otf"), 28)
    x, y = 130, int(H * 0.80)
    for layer, col, dx in ((sh, (0, 0, 0, 190), 3), (img, (255, 255, 255, 255), 0)):
        d = ImageDraw.Draw(layer)
        d.rectangle((x - 26 + dx, y - 34 + dx, x - 20 + dx, y + 58 + dx), fill=(245, 160, 40, 255) if layer is img else col)
        d.text((x + dx, y + dx), l1, font=f1, fill=col, anchor="lm")
        d.text((x + 2 + dx, y + 46 + dx), l2, font=f2, fill=col, anchor="lm")
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    Image.alpha_composite(sh, img).save(os.path.join(out, nome))


letreiro("letreiro_sandra.png", "SANDRA", "AMIGA DO BEM")


def cartela_branca_empresa(nome, empresa):
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Medium.otf"), 34)
    f2 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Bold.otf"), 92)
    cinza, escuro = (70, 70, 70), (25, 25, 25)
    spaced(d, (W / 2, H * 0.36), "AGRADECEMOS AOS AMIGOS DA", f1, cinza, 3)
    spaced(d, (W / 2, H * 0.50), empresa, f2, escuro, 22)
    spaced(d, (W / 2, H * 0.64), "POR NOS AJUDAR A TRANSFORMAR VIDAS", f1, cinza, 3)
    img.save(os.path.join(out, nome))


def cartela_branca_logo(nome, logo):
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    lg = Image.open(logo).convert("RGBA"); lg = lg.crop(lg.getbbox()).resize((300, 300), Image.LANCZOS)
    img.paste(lg, ((W - 300) // 2, int(H * 0.22)), lg)
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Bold.otf"), 34)
    f2 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Book.otf"), 28)
    spaced(d, (W / 2, H * 0.58), "DESDE 1993", f1, (40, 40, 40), 3)
    spaced(d, (W / 2, H * 0.58 + 42), "TRANSFORMANDO VIDAS", f1, (40, 40, 40), 3)
    spaced(d, (W / 2, H * 0.72), "amigosdobem.org", f2, (90, 90, 90), 2)
    img.save(os.path.join(out, nome))


cartela_branca_empresa("cartela_branca_1.png", "ELECTROLUX")
cartela_branca_logo("cartela_branca_2.png", os.path.join(out, "ADB_COLOR.png"))


def cartela_branca_logo_empresa(nome, logo_path, largura=560):
    from PIL import ImageChops
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    lg = Image.open(logo_path).convert("RGB")
    bbox = ImageChops.invert(lg.convert("L")).point(lambda v: 255 if v > 12 else 0).getbbox()
    lg = lg.crop(bbox); lg = lg.resize((largura, int(lg.size[1] * largura / lg.size[0])), Image.LANCZOS)
    x, y = (W - lg.size[0]) // 2, int(H * 0.50 - lg.size[1] / 2)
    img.paste(ImageChops.multiply(img.crop((x, y, x + lg.size[0], y + lg.size[1])), lg), (x, y))
    f1 = ImageFont.truetype(os.path.join(fonts, "Metrisch-Medium.otf"), 34)
    spaced(d, (W / 2, H * 0.50 - lg.size[1] / 2 - 70), "AGRADECEMOS AOS AMIGOS DA", f1, (70, 70, 70), 3)
    spaced(d, (W / 2, H * 0.50 + lg.size[1] / 2 + 70), "POR NOS AJUDAR A TRANSFORMAR VIDAS", f1, (70, 70, 70), 3)
    img.save(os.path.join(out, nome))


cartela_branca_logo_empresa("cartela_branca_1.png", os.path.join(os.path.dirname(out), "logo_dl", "electrolux_logo_black.jpg"))
