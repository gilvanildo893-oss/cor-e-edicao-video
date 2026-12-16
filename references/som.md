# Som — trilha, efeitos, voz e mixagem

## 1. Trilha

**Prestação de contas:** alegre, tom maior, instrumental, "sentimento de quem ganha um presente", com pegada **corporativa**; começa no 1º quadro. Nunca melancólica. Uma trilha diferente por empresa. Pastas boas: `Happy`, `Good Vibes`, `Motivation` (biblioteca da equipe). Recusadas: "Upbeat Uplifting Indie Pop", "Raízes do Sertão #3", "Baião pro mundo inteiro", trilha-sem-creditos.
- Quando ela quer escolher, mande 3 opções soltas (sem pôr no vídeo).
- Trilha aprovada não se troca sem ela pedir.
- **Loop de trecho escolhido:** toque o trecho INTEIRO até o segundo exato pedido, depois volte para o MEIO do trecho (no compasso) e repita, com crossfade curto (`scripts/loop_exato.py`). Ex. aprovados: 21 → 37,097 s volta 29,877 s (xf 0,25); 0 → 17,95 s volta 8,933 s (xf 0,6).
- Só a trilha mudou → refaça só o áudio sobre a imagem já renderizada (segundos, não minutos).

**Informativo (Susuarana):** trilha **de ação** (percussão) na viagem sem fala; quando entra fala, trilha **calma, mas não emotiva** (piano emotivo foi trocado); cross-fade de potência igual (~1,2 s), nunca corte seco. Usadas: Mixkit 676 (ação), 52 "The Long Road" (calma), 31 "Dreaming Big" (final).

## 2. Efeitos (SFX)

- Muitos efeitos, várias camadas, mas **um efeito diferente em cada corte** — nunca o mesmo whoosh repetido.
- Efeito sincronizado com a ação: chave (clique) → motor ligando **alto** (~nível da fala) só enquanto gira a chave + ~1 s → som do caminhão andando na cena seguinte.
- Impacto no começo do vídeo pode soar como ruído: tirar se ela reclamar.
- Fonte usada: Mixkit (grátis). Os títulos das páginas de categoria às vezes estão desalinhados — ouça antes de usar.
- Para colocar um efeito no corte: alinhar o pico de energia do arquivo no instante do corte (função `no_corte` do exemplo).

## 3. Som real da câmera

- Preferir o som original (água caindo, motor, ambiente) a efeito de biblioteca quando existir — efeito de água de banco soou "estranho".
- Processamento **leve**: highpass 80 Hz + EQ suave (ex.: +3 dB em 4,5 kHz para o brilho da água). Denoise/compressor pesado deixa artificial ("quero natural").
- Confira se o clipe tem áudio (alguns não têm) e se o trecho não tem fala de alguém; diga com honestidade de onde veio o som.
- Câmeras com 4 faixas: confira o volume de cada faixa (faixa muda ≠ câmera lenta).

## 4. Voz

- Voz sempre clara e acima de tudo. Ruído antes da fala: denoise leve (`afftdn nr=5`) — forte deixa "equalizada"; presença +2,5 dB em 3 kHz para deixar evidente.
- Compressor na voz (`acompressor threshold=0.1 ratio=3 makeup=1.5`) para subir de verdade; só subir o volume não adianta porque o loudnorm devolve.
- Normalizar cada fala por RMS para um alvo (−15 a −18 dB) e checar trechos baixos ("a voz do homem está um pouquinho baixa").

## 5. Mixagem

- Faixas separadas: fala, ambiente, efeitos, música.
- Música sob fala ~15–20 dB abaixo da voz (trilha densa precisa de ~20 dB): ducking para ~0,35 com rampas suaves; abaixar também sob o motor e a água quando forem protagonistas.
- **Ambiente/água abaixa sob a fala e volta quando a fala termina** (estava mais alta que a voz da mãe).
- Final: fade-out de ~1,5 s.
- Loudness: −14 LUFS, pico −1,5 dB. Em mix com ducking, normalize com ganho fixo (2 passadas) para o loudnorm dinâmico não desfazer o abaixamento.
- Áudio que não toca no player do chat: remover faixa de dados/timecode da Canon (`-map 0:v -map 1:a -dn -map_metadata -1`), AAC LC 44,1 kHz.
