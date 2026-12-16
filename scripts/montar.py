"""Monta um vídeo a partir de um roteiro JSON (EDL) usando ffmpeg.

Roteiro:
{
 "base": pasta raiz dos brutos, "saida": arquivo final, "grade": filtro de cor,
 "video": [{"src","in","dur","mov": "in|out|left|right|none","amt":0.08,"trans":"cut|dissolve","td":0.8}],
 "audio": [{"src","in","dur","at","vol","fi","fo"}],
 "musica": {"src","at","vol","fi","fo","dur"},
 "overlays": [{"png","at","dur","fi","fo"}],
 "fade_in": s, "fade_out": s
}
"""
import json, os, subprocess, sys

FPS = "24000/1001"
W, H = 1920, 1080

ed = json.load(open(sys.argv[1], encoding="utf-8-sig"))
work = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "_seg")
os.makedirs(work, exist_ok=True)
base = ed["base"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from cor_log import gerar_lut, medir
COR = ed.get("cor", {})  # parâmetros globais do look (iguais em todos os planos)
NORM_CACHE = {}


_DIM = {}


def _dim(src):
    if src not in _DIM:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
        _DIM[src] = (int(o[0]), int(o[1]))
    return _DIM[src]


def src_w(src):
    return _dim(src)[0]


def src_h(src):
    return _dim(src)[1]


def mascara(path, m):
    """Máscara em escala de cinza (branco = onde o ajuste age), com borda suave."""
    im = Image.new("L", (W, H), 0)
    if m["tipo"] == "linear":  # degradê a partir de uma borda
        lado, ini, fim = m["lado"], m["ini"], m["fim"]  # frações a partir da borda
        a = np.linspace(0, 1, H if lado in ("baixo", "cima") else W)
        if lado in ("baixo", "direita"):
            a = a[::-1]
        g = np.clip((fim - a) / max(fim - ini, 1e-3), 0, 1)
        g = g[:, None] * np.ones((1, W)) if lado in ("baixo", "cima") else np.ones((H, 1)) * g[None, :]
        im = Image.fromarray((g * 255 * m.get("forca", 1.0)).astype(np.uint8))
    elif m["tipo"] == "oval":  # janela oval no assunto
        d = ImageDraw.Draw(im)
        cx, cy, rx, ry = m["cx"] * W, m["cy"] * H, m["rx"] * W, m["ry"] * H
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=int(255 * m.get("forca", 1.0)))
        im = im.filter(ImageFilter.GaussianBlur(m.get("suave", 0.35) * min(rx, ry)))
    im.save(path)
TREMIDO = json.load(open(ed["tremido"])) if ed.get("tremido") else {}


def checar(v, d_total):
    """Avisa se o trecho passa do fim do clipe ou cai em bloco tremido/desfocado."""
    key = v["src"].replace("\\", "/")
    info = TREMIDO.get(key)
    if not info or v.get("sem_checar"):  # "sem_checar": true no plano = trecho conferido a olho (ex.: sujeito andando perto da câmera engana o detector)
        return
    a, b = v["in"], v["in"] + d_total
    if b > info["dur"] - 0.05:
        raise SystemExit(f"ERRO {key}: trecho {a}-{b:.2f} passa do fim do clipe ({info['dur']}s)")
    ruins = [bl["t"] for bl, c in zip(info["blocos"], info["linha"]) if c in "x#b" and bl["t"] + 0.5 > a and bl["t"] < b]
    if ruins:
        raise SystemExit(f"ERRO {key}: trecho {a}-{b:.2f} tem tremido/desfoque em {ruins}")


def mov_filter(m, amt, d):
    big = 1 + amt
    if m == "in":
        z = f"(1+{amt}*t/{d})"
    elif m == "out":
        z = f"({big}-{amt}*t/{d})"
    else:
        z = None
    if z:
        # escala por quadro e recorta no centro: push-in / pull-out suave
        return (f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=bicubic,"
                f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2")
    bw, bh = int(W * big) // 2 * 2, int(H * big) // 2 * 2
    if m == "left":
        x = f"({bw}-{W})*(1-t/{d})"
    elif m == "right":
        x = f"({bw}-{W})*t/{d}"
    else:
        x = f"({bw}-{W})/2"
    return f"scale={bw}:{bh}:flags=bicubic,crop={W}:{H}:'{x}':({bh}-{H})/2"


# 1) cada plano vira um segmento já corrigido e com movimento
segs = []
FPS_F = 24000 / 1001
_cursor = 0.0  # fim do plano anterior na linha do tempo (s)
for i, v in enumerate(ed["video"]):
    out = os.path.join(work, f"v{i:02d}.mp4")
    d = v["dur"]
    if v.get("trans") == "dissolve":
        d_total = d + v.get("td", 0.8)  # sobra para a fusão
    else:
        d_total = d
    # nº exato de quadros pela posição na linha do tempo: sem isso cada plano
    # arredonda para cima e os cortes escorregam (~0,3 s no fim; dessincroniza a fala)
    _ini = _cursor - (v.get("td", 0.8) if v.get("trans") == "dissolve" else 0.0)
    _cursor = _ini + d_total
    v["_n"] = round(_cursor * FPS_F) - round(_ini * FPS_F)
    v["_len"] = v["_n"] / FPS_F
    if v.get("png"):
        src_args = ["-loop", "1", "-framerate", FPS, "-t", f"{d_total + 0.1}", "-i", v["png"]]
        vf = f"scale={W}:{H},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
    else:
        vel = v.get("vel", 1.0)  # >1 acelera (ex.: slow 120p conformado -> 2x), <1 desacelera
        if not v.get("ignorar_checagem"):
            checar(v, d_total * vel)
        src = os.path.join(base, v["src"])
        src_args = ["-ss", f'{v["in"]}', "-t", f"{(d_total + 0.1) * vel:.3f}", "-i", src]  # sobra; o corte exato é -frames:v
        estab = ""
        if v.get("estabilizar"):  # vidstab em 2 passadas (análise do trecho de origem)
            trf = f"v{i:02d}.trf"
            subprocess.run(["ffmpeg", "-v", "error", "-y", *src_args, "-vf",
                            f"vidstabdetect=shakiness=8:accuracy=15:result={trf}", "-f", "null", "-"], check=True, cwd=work)
            estab = f"vidstabtransform=input={trf}:smoothing={v.get('suavidade', 30)}:optzoom=1:interpol=bicubic,"
        tempo = f"setpts=PTS/{vel}," + (f"minterpolate=fps={FPS}:mi_mode={v.get('interp', 'blend')}:mc_mode=aobmc:vsbmc=1," if vel < 1 else "") if vel != 1 else ""
        mov = mov_filter(v.get("mov", "none"), v.get("amt", 0.08), d_total)
        glow = COR.get("glow", 0.0)
        acabamento = (f"format=gbrpf32le,split[ga][gb];[gb]gblur=sigma=16[gbl];[ga][gbl]blend=all_mode=softlight:all_opacity={glow}," if glow else "")
        if v.get("pronto"):
            # material já finalizado (acervo): só encaixa no tom do vídeo, sem LOG
            vf = (f"[0:v]fps={FPS},setpts=PTS-STARTPTS,scale={W}:{H}:flags=bicubic,{v.get('ajuste', 'null')},"
                  f"{mov},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[vout]")
            extra = []
        elif COR.get("modo") == "basico":
            # LUT técnica (709 ou Wide DR, escolhida pela cena) + correção básica; nada de look/máscara/glow/grão
            import cor_basica
            if v["src"] not in NORM_CACHE:
                NORM_CACHE[v["src"]] = cor_basica.auto(src, v["in"], d_total * vel, alvo=COR.get("alvo", 0.42), externa=v.get("externa", False), fonte=v.get("fonte", "clog3"))
            p = dict(NORM_CACHE[v["src"]])
            for k_, d_ in v.get("basico", {}).items():  # ajuste fino por plano (soma; texto substitui)
                p[k_] = d_ if isinstance(d_, str) else p.get(k_, 0) + d_
            cor_basica.gerar_lut(os.path.join(work, f"v{i:02d}_base.cube"), p)
            extra = []
            enq = v.get("enquadre")  # recorte mais fechado: {"zoom":1.3,"x":0.5,"y":0.4}
            crop = (f"crop=iw/{enq['zoom']}:ih/{enq['zoom']}:(iw-iw/{enq['zoom']})*{enq.get('x', 0.5)}:(ih-ih/{enq['zoom']})*{enq.get('y', 0.5)},"
                    if enq else "")
            vf = (f"[0:v]setpts=PTS-STARTPTS,{estab}{crop}{tempo}fps={FPS},format=gbrp16le,lut3d=v{i:02d}_base.cube:interp=tetrahedral,"
                  f"scale={W}:{H}:flags=bicubic,{mov},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[vout]")
            print("  cor", v["src"], {k_: p[k_] for k_ in p if k_ != "wb"}, flush=True)
        else:
            # mesma medição para todos os cortes do mesmo clipe (pele/tom não muda entre cortes)
            if v["src"] not in NORM_CACHE:
                stops, wb, _ = medir(src, v["in"], d_total)
                exp = -stops if abs(stops) > 0.3 else 0.0  # não mexe no que está bom
                NORM_CACHE[v["src"]] = (float(np.clip(exp, -3.0, 1.5)), wb)
            exp, wb = NORM_CACHE[v["src"]]
            p = dict(COR.get("lut", {}))
            p.update(wb=wb, exp=exp + v.get("exp_ajuste", 0.0))
            p.update(v.get("cor", {}))
            gerar_lut(os.path.join(work, f"v{i:02d}_base.cube"), p)
            masks = v.get("mascaras", [])
            extra = []
            chain = [f"[0:v]fps={FPS},setpts=PTS-STARTPTS,format=gbrp16le,split={len(masks) + 1}" +
                     "".join(f"[s{k}]" for k in range(len(masks) + 1)),
                     f"[s0]lut3d=v{i:02d}_base.cube:interp=tetrahedral[g0]"]
            for k, m in enumerate(masks, 1):
                pm = dict(p); pm["exp"] = p["exp"] + m["stops"]
                gerar_lut(os.path.join(work, f"v{i:02d}_m{k}.cube"), pm)
                mascara(os.path.join(work, f"v{i:02d}_m{k}.png"), m)
                extra += ["-loop", "1", "-framerate", FPS, "-t", f"{d_total}", "-i", f"v{i:02d}_m{k}.png"]
                chain.append(f"[s{k}]lut3d=v{i:02d}_m{k}.cube:interp=tetrahedral[l{k}]")
                chain.append(f"[{k}:v]format=gray,scale={src_w(src)}:{src_h(src)},format=gbrp16le[k{k}]")
                chain.append(f"[g{k - 1}][l{k}][k{k}]maskedmerge[g{k}]")
            last = f"[g{len(masks)}]"
            grao = COR.get("grao", 0)
            chain.append(f"{last}scale={W}:{H}:flags=bicubic,{acabamento}{mov},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
                         + (f"noise=c0s={grao}:c0f=t," if grao else "") + "setsar=1[vout]")
            vf = ";".join(chain)
        cmd = ["ffmpeg", "-v", "error", "-y", *src_args, *extra, "-an", "-filter_complex", vf, "-map", "[vout]",
               "-r", FPS, "-frames:v", str(v["_n"]), "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out]
        # reaproveita o segmento se nada mudou (mesmos parâmetros e mesmo código de cor)
        _d = os.path.dirname(os.path.abspath(__file__))
        chave = json.dumps([v, COR, open(os.path.join(_d, "cor_log.py"), encoding="utf-8").read(),
                            open(os.path.join(_d, "cor_basica.py"), encoding="utf-8").read()], sort_keys=True, default=str)
        kfile = out + ".chave"
        if os.path.exists(out) and os.path.exists(kfile) and open(kfile, encoding="utf-8").read() == chave:
            segs.append(out)
            print("segmento", i, v.get("src"), "(reaproveitado)", flush=True)
            continue
        subprocess.run(cmd, check=True, cwd=work)
        open(kfile, "w", encoding="utf-8").write(chave)
        segs.append(out)
        print("segmento", i, v.get("src"), flush=True)
        continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src_args, "-an", "-vf", vf,
                    "-r", FPS, "-frames:v", str(v["_n"]), "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out], check=True, cwd=work)
    segs.append(out)
    print("segmento", i, v.get("src", v.get("png")), flush=True)

# 2) junta: corte seco = concat, fusão = xfade
inputs, fc = [], []
for s in segs:
    inputs += ["-i", s]
for i in range(len(segs)):
    fc.append(f"[{i}:v]settb=1/24000,setpts=PTS-STARTPTS[n{i}]")
cur = "[n0]"
t_end = ed["video"][0]["_len"]
for i in range(1, len(segs)):
    v = ed["video"][i]
    lab = f"[x{i}]"
    if v.get("trans") == "dissolve":
        td = v.get("td", 0.8)
        fc.append(f"{cur}[n{i}]xfade=transition=fade:duration={td}:offset={t_end - td:.3f},settb=1/24000{lab}")
        t_end += v["_len"] - td
    else:
        fc.append(f"{cur}[n{i}]concat=n=2:v=1:a=0,settb=1/24000{lab}")
        t_end += v["_len"]
    cur = lab
total = t_end

# 3) letreiros (PNG com transparência)
n = len(segs)
for k, o in enumerate(ed.get("overlays", [])):
    inputs += ["-loop", "1", "-framerate", FPS, "-t", f'{o["at"] + o["dur"]}', "-i", o["png"]]
    idx = n + k
    fi, fo = o.get("fi", 0.6), o.get("fo", 0.6)
    fc.append(f"[{idx}:v]format=rgba,fade=in:st={o['at']}:d={fi}:alpha=1,"
              f"fade=out:st={o['at'] + o['dur'] - fo}:d={fo}:alpha=1[o{k}]")
    fc.append(f"{cur}[o{k}]overlay=0:0:enable='between(t,{o['at']},{o['at'] + o['dur']})'[ov{k}]")
    cur = f"[ov{k}]"
fade_in, fade_out = ed.get("fade_in", 0), ed.get("fade_out", 0)
vchain = []
if fade_in:
    vchain.append(f"fade=in:st=0:d={fade_in}")
if fade_out:
    vchain.append(f"fade=out:st={total - fade_out:.3f}:d={fade_out}")
vchain.append("scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")
fc.append(f"{cur}{','.join(vchain)}[vout]")

# 4) áudio: falas/ambiente + trilha
def grafo_audio(idx0):
    ain, afc, a_labels = [], [], []
    idx = idx0
    for j, a in enumerate(ed.get("audio", [])):
        ain += ["-ss", f'{a["in"]}', "-t", f'{a["dur"]}', "-i", os.path.join(base, a["src"])]
        fi, fo = a.get("fi", 0.15), a.get("fo", 0.15)
        ms = int(a["at"] * 1000)
        afc.append(f"[{idx}:a:{a.get('canal', 0)}]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={a.get('vol', 1)},"
                   + ("acompressor=threshold=0.1:ratio=3:attack=5:release=150:makeup=1.5," if a.get("comp") else "")
                   + f"afade=in:st=0:d={fi},afade=out:st={a['dur'] - fo}:d={fo},adelay={ms}|{ms}[a{j}]")
        a_labels.append(f"[a{j}]")
        idx += 1
    m = ed.get("musica")
    if m:
        ain += ["-ss", f'{m.get("in", 0)}', "-t", f'{total - m["at"]}', "-i", m["src"]]
        ms = int(m["at"] * 1000)
        # abaixa a trilha sob a fala (rampas suaves): "abaixar": [[ini, fim(, nivel)], ...] em tempo do vídeo
        duck = ""
        if m.get("abaixar"):
            r, g = m.get("rampa", 0.6), m.get("nivel", 0.3)
            fat = []
            for faixa in m["abaixar"]:
                a0, b0 = faixa[0] - m["at"], faixa[1] - m["at"]
                gi = faixa[2] if len(faixa) > 2 else g
                D = f"clip((t-{a0 - r:.3f})/{r},0,1)*clip(({b0 + r:.3f}-t)/{r},0,1)"
                fat.append(f"(1-{1 - gi:.3f}*{D})")
            duck = f"volume='{'*'.join(fat)}':eval=frame,"
        afc.append(f"[{idx}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,{duck}volume={m['vol']},"
                   f"afade=in:st=0:d={m.get('fi', 1.5)},afade=out:st={total - m['at'] - m.get('fo', 2.5):.3f}:d={m.get('fo', 2.5)},"
                   f"adelay={ms}|{ms}[mus]")
        a_labels.append("[mus]")
    mix = (f"{''.join(a_labels)}amix=inputs={len(a_labels)}:normalize=0:dropout_transition=0,"
           f"asetpts=N/SR/TB,atrim=0:{total:.3f}")
    return ain, afc, mix


# normalização em 2 passadas (ganho fixo: não desfaz o abaixamento da trilha sob a fala)
ain, afc, mix = grafo_audio(0)
LN = f"loudnorm=I={ed.get('lufs', -16)}:TP=-1.5:LRA=20"
med = subprocess.run(["ffmpeg", "-hide_banner", "-y", *ain, "-filter_complex", ";".join(afc + [f"{mix},{LN}:print_format=json[m]"]),
                      "-map", "[m]", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
mj = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
ln = (f"{LN}:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
      f"measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true")
if ed.get("video_de"):  # só troca o áudio: reaproveita a imagem de um render já pronto (sem regravar o vídeo)
    ain, afc, mix = grafo_audio(1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ed["video_de"], *ain, "-filter_complex", ";".join(afc + [f"{mix},{ln},aresample=48000[aout]"]),
                    "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
                    "-t", f"{total:.3f}", ed["saida"]], check=True)
    print("ok (só áudio)", ed["saida"], f"{total:.1f}s"); raise SystemExit
ain, afc, mix = grafo_audio(n + len(ed.get("overlays", [])))
inputs += ain
fc += afc
fc.append(f"{mix},{ln},aresample=48000[aout]")
print("áudio medido", mj["input_i"], "LUFS")

subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                "-map", "[vout]", "-map", "[aout]", "-r", FPS, "-c:v", "libx264", "-crf", ("20" if ed.get("previa") else "8"),  # prévia p/ aprovação: rápida
                "-preset", ("veryfast" if ed.get("previa") else "slow"), "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "320k",
                "-movflags", "+faststart", "-t", f"{total:.3f}", ed["saida"]], check=True)
print("ok", ed["saida"], f"{total:.1f}s")
