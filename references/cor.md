# Correção de cor — o que funciona e o que foi reprovado

Material típico: Canon C-Log3 / Cinema Gamut, 4K 23,976; às vezes celular (já Rec.709).
Teoria completa: `ESTUDO_COLOR_GRADE.md`. Este arquivo é a prática aprovada.

## 1. Princípio

Prestação de contas e informativo são **documentais**: o público precisa acreditar no que vê. Cor limpa, natural, pele verdadeira, sem estouro.
- Reprovado em 26/11: look quente estilo Fuji, glow, grão, máscaras criativas ("a correção de cor está muito ruim").
- Reprovado em 15/12: troca de céu ("não faz sentido colocar um céu ali") — céu estourado se trata só com ombro/tom, ou fica branco.
- Look criativo (nó VISUAL, película, two-strip) **só se ela pedir**, e só onde combina (ver §8).

## 2. Ordem dos nós (método Marcelo Sant'Anna, adaptado)

1. **Exposição/contraste** (lift, gain, offset, contraste com pivô baixo ~0,28 para não afundar rosto)
2. **Janelas** (vinheta invertida gama −0,15, céu altas −0,12, janela em cada rosto)
3. **Balanço** pelo offset/ganho em linear (printer lights), não temperatura/tint
4. **Saturação** subtrativa por cor (densidade): verde e amarelo com menos sat e mais densidade; pele sat ~0,88
5. **CST** log → Rec.709 (nunca subir contraste/sat direto no LOG; entrada e saída sempre em par)
6. **Visual** (película ~0,30) — só quando pedido

Testar versões, mostrar nó a nó numa folha (`scripts/nos_grade.py <config>`), copiar o grade para cenas do mesmo contexto.

## 3. LUT técnica e correção básica (`scripts/cor_basica.py`, `cor_log.py`)

- LUT por cena: BT.709 quando a cena tem pouca latitude; Wide DR quando > 4 % estoura no 709.
- Exposição: mediana ~0,48 como ponto de partida — **mas costuma ficar escuro**. O que funciona é somar no básico de cada cena:
  - coberturas `{"exp": +0.88, "sombras": +0.27}`
  - celular (fonte 709) `{"exp": +0.73, "sombras": +0.24}`
  - depoimento `{"exp": +0.33, "sombras": +0.12}` (cobertura bem clara, depoimento mais contido)
- Externa: `externa: true` → Wide DR + compressão de altas antes da LUT + realce negativo até nada passar de 0,92.
- `branco_clip`: ombro smoothstep do joelho 0,40 até 0,90, **só no neutro** (céu/nuvem), com peso por croma/luma — senão sobe a pele ao sol.
- Céu no teto do C-Log3 (~0,923 no código) não tem textura: não insistir; não deixar platô cinza em 0,72.
- Abrir sombras sem inflar saturação (parte aditiva + fator de sat).

## 4. Pele

- Medir **sempre com máscara de pele YCbCr**, nunca com caixa (cabelo e colete contaminam). Alvo: matiz ~20–25°, croma ~0,13–0,18.
- "Pele laranja" costuma ser medição errada; o problema real costuma ser luz (luma baixa). Corrigir com janela suave na pessoa inteira (gama +0,12…+0,38, sat 0,8).
- **O rosto deve ser o ponto mais iluminado** da cena (~0,30 de luma em cena externa contrastada).
- Pele quase estourada: o vermelho trava; baixar a luz deixa cinza/ciano. Usar `pele_altas` em `janelas.ajustar` (gama +0,30, altas −0,60, pele_altas 1,0). Olhe a **cor** da mancha, não só a luz.
- Mesma pessoa com o mesmo tom em todas as cenas/fotos (igualar croma Lab da pele; ajuste que aumenta cor só dentro da máscara da pessoa, senão madeira e parede ficam laranja).

## 5. Verde seco, céu, água, marca

- Vegetação do sertão no Log→709 tem matiz ~55–90° (verde-amarelado), não 120°. Medir antes. Aprovado: ~45 % do croma com toque quente = **verde oliva**. Tirar toda a cor ficou "muito seco, não tá natural".
- Proteger cores puras e claras (croma > 0,3): colete amarelo, logo laranja — cor de marca é intocável.
- Água em destaque: vem de **contraste local (+0,4)**, não de ganho de azul (fica neon/roxo). Janela da água com `qualificar.sem_quente` (tira pele, camisa vermelha, mangueira).
- Gradiente em céu estourado: pouco (exp −0,28, sat 0,6), senão vira parede cinza-azulada.

## 6. Janelas, máscaras e rastreio (`scripts/janelas.py`, `render_grade.py`)

- Máscara na **pessoa inteira** (cabelo, rosto, roupa, braços). Só no rosto fica "recortado". Passos de ~5 %.
- Janela de rosto **com qualificador** (luma ≤ 0,80) senão vaza no céu e faz halo.
- Rastreio: fluxo óptico de pontos escorrega do rosto; o que funciona é `TrackerMIL` (OpenCV) numa caixa da cabeça inteira, para frente e para trás a partir do quadro de referência (`rastrear: true`, chave `caixa`).
- Máscara estática por PNG com blur gaussiano + `split/curves/alphamerge/overlay` no ffmpeg funciona bem em cenas de câmera parada (Susuarana 1901/1958).
- OpenCV não grava em caminho com acento: `cv2.imencode(...).tofile()`.

## 7. Igualar todas as cenas a um tom só (aprovado com elogio em 16/12 — Susuarana v20)

Pedido: "todo vídeo tem que ficar em uma tabela de cor só… cenas mais escuras, outras mais claras, mais quente, outra neutro… um estilo só de cor".

Scripts: `scripts/igualar_cenas/medir_cor.py` → `igualar_cor.py` → `folha_cor.py` (eles leem a lista `SEG` do script de montagem; ajuste os caminhos).
1. LUT base aprovada em todas as cenas. Medir 3 quadros por cena (25/50/75 %): p2/p50/p98 da luminância; r/g e b/g em pixels quase neutros (sat < 0,25, 0,2 < Y < 0,85); saturação média.
2. Gerar um `.cube` 33³ por cena:
   - **curva só na luminância** (R, G, B escalados juntos → não muda matiz). Meio-tom externo alvo ~0,62 (anda 80 % do caminho); cenas de sombra/interior mais escuras de propósito (cabine 0,30–0,40; embaixo do caminhão 0,34);
   - preto leitoso puxado 60 % para 0,03; branco p98 → 0,93;
   - balanço para neutro levemente quente (r/g 1,00, b/g 0,92), 70 % do caminho, **limitado a ±5 %**;
   - saturação (alvo/medido)^0,4, limitada 0,85–1,15;
   - fora da faixa: puxar para o cinza da mesma luminância, nunca cortar por canal.
3. Folha lado a lado (antes × depois) e só então renderizar.

**Reprovado/descartado:** curvas RGB por canal + malha fechada agressiva → céu e terra alaranjados, contraste esmagado, look teal-orange.

Justificativa que ela aceitou: documental pede cor crível; neutro levemente quente = sol do sertão e pele natural; água e caixas azuis viram a cor mais viva da imagem (o assunto); um padrão só faz o espectador não perceber os cortes.

Cena nova num vídeo já aprovado: meça e gere a LUT só dela; as outras ficam idênticas (o cache de segmentos garante isso). Se ela perceber diferença, diga com honestidade o que mudou (só a cena nova).

## 8. Quando um estilo combina

- **Two-strip** (laranja/rosado × teal): combina com cena de cores aleatórias sem marca, época/nostalgia, peça artística. **Não** com cor de marca, prestação, cena cuja informação está numa cor (comida, céu, verde), pele com luz mista. No teste deixou o colete rosa.
- "Moody" monocromático teal com vinheta forte: clima, não serve para prestação.
- Regra: antes de propor um look, veja o que tem em cena (marca, pele, céu, verde) e o objetivo da peça. Ofereça só o que serve, explicando por quê, com antes/depois.

## 9. Conferência

- `scripts/escopos.py saida.png img1 [img2…]`: waveform + vectorscope como no DaVinci — usar em todo teste.
- Referências medidas de um bom grade: preto ~0,01 sem esmagar; branco ~0,93 com textura; croma contido (~0,09); pele ~25°, croma ~0,18; verde oliva 66–80°.
- Ela gosta de ver vários quadros da mesma cena; mande antes/depois.
