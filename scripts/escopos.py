"""Escopos como no DaVinci (waveform de luma + vectorscope), para eu "ver" a cor como colorista.

Uso: python escopos.py saida.png img1.png [img2.png ...]   -> uma coluna por imagem, lado a lado
Waveform: eixo X = posição na imagem, eixo Y = luz (16 preto, 235 branco). Linha reta no topo = céu/branco achatado.
Vectorscope: centro = cinza; distância = saturação; ângulo = matiz (linha da pele ~ entre vermelho e amarelo).
"""
import sys, subprocess, os

saida, imgs = sys.argv[1], sys.argv[2:]
fc, ins = [], []
for i, p in enumerate(imgs):
    ins += ["-i", p]
    fc.append(f"[{i}]scale=640:360,split=3[i{i}][w{i}][v{i}];"
              f"[w{i}]format=yuv444p,waveform=c=1:d=overlay:g=green:fl=numbers+dots:i=0.06,scale=640:256[wf{i}];"
              f"[v{i}]format=yuv444p,vectorscope=m=color3:g=green:i=0.12,scale=256:256,pad=640:256:192:0[vs{i}];"
              f"[i{i}][wf{i}][vs{i}]vstack=3[c{i}]")
fc.append("".join(f"[c{i}]" for i in range(len(imgs))) + (f"hstack={len(imgs)}" if len(imgs) > 1 else "null"))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), saida], check=True)
print(saida)
