# Prévia, exportação e organização

## Prévia (para aprovar)
- Rápida: CRF ~20, preset veryfast (ou o render padrão do script). Nunca esperar qualidade máxima para mostrar.
- Uma versão por vez, numerada (`…_previa_vNN.mp4`); ao gerar a nova, **apagar a anterior**. Reprovada → apagar na hora.
- Mandar como anexo; ela assiste no chat.

## Final (só depois da aprovação, e só o que ela pedir)
- Pasta `RENDER` (ou `#RENDER`) do job.
- **VÍDEO_FINAL_ALTA.mp4:** segmentos sem perda (`-qp 0`), H.264 High CRF 8 preset slow (~50 Mbps em 1080p), 8 bits 4:2:0, Rec.709 faixa TV com tags (`-colorspace bt709 -color_primaries bt709 -color_trc bt709`), AAC 320k, −14 LUFS.
- **VÍDEO_FINAL_BAIXA.mp4 (WhatsApp ≤ 150 MB):** 1080p, H.264 CRF 18, `-maxrate 20M -bufsize 40M`, preset slow, AAC 192–256k, tags bt709. Vídeo com muita água/movimento: 2 passadas com `-b:v = 150 MB × 8 / duração − áudio`, com folga. Conferir o tamanho.
- Ela pode pedir só a BAIXA para mandar para aprovação; a ALTA fica para quando pedir.
- Versão nova aprovada → a anterior vai para a Lixeira. Não guardar versões antigas.
- Estimar tempo de render com honestidade quando ela perguntar.

## Detalhes técnicos que já deram problema
- Arredondamento de quadros por segmento desliza os cortes (~0,03 s/cena). Calcular o número exato de quadros pela posição na linha do tempo e gravar com `-frames:v`.
- Cortar o fim com `-c copy -t` não remove quadros com B-frames: para tirar os últimos N quadros, reencode com `-frames:v (total−N)`.
- Lista de concat em UTF-8 (caminhos com acento). drawtext: ":" quebra o texto; expressões animadas entre aspas.
- Conferir cortes depois do render: `select='gt(scene,0.25)',showinfo`.

## Organização do job
- Brutos em `VIDEOS`, projeto em `PROJECT`, renders em `RENDER`.
- Scripts e caches no `PROJECT`; scratchpad só para testes (é apagado).
- Ao fechar uma versão base, deixar `LEIA_PRIMEIRO_<PROJETO>.md` + `AGENTS.md` (para Codex ou outro assistente) e uma cópia congelada do script (`…_vNN_BASE.py`).
