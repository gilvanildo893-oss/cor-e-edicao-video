---
name: cor-e-edicao-video
description: Correção de cor (color grade) e edição de vídeo documental/institucional do jeito que a Bruna (Marketing Amigos do Bem) aprova — Canon C-Log3 para Rec.709, cor natural e um tom só no vídeo inteiro, igualação de cenas por LUT, janelas/máscaras na pessoa, ritmo de cortes, gancho, trilha e efeitos, mixagem e loudness, prévia e exportação ALTA/BAIXA. Use sempre que for corrigir cor, igualar cenas, montar ou ajustar um vídeo (prestação de contas, Reels informativo, depoimento, cobertura), escolher trilha/efeitos, ou exportar a versão final.
---

# Cor e edição de vídeo

Tudo o que foi aprendido, testado e aprovado (ou reprovado) em cor e edição nos vídeos da Amigos do Bem: prestações de contas (Electrolux, Ortobom), depoimentos, parque aquático e o Reels informativo "Pipas no Povoado Susuarana". As regras daqui vieram de pedidos e reprovações reais da editora — **valem acima de qualquer "boa prática" genérica**.

## Antes de tudo: como ela trabalha

1. **Vídeo novo → proposta em texto primeiro.** Linha/história, gancho, estilo, estrutura, trilha e cor, justificados pelos estudos. Só mexer no material depois do ok. Ver `references/edicao.md` (ficha de recomendação).
2. **Ler o pedido inteiro.** Números que ela dá (segundos, %) são fixos. Ela fala por áudio transcrito: "8 milissegundos" pode querer dizer 0,8 s — interprete pelo contexto e diga como interpretou.
3. **Nunca tirar, trocar ou "melhorar" o que ela não pediu** (cena, cor, trilha, foto já aprovada). Achou um problema → avise e pergunte.
4. **Prévia rápida para aprovar; qualidade máxima só depois do ok.** Cada prévia nova substitui a anterior (apagar a velha). Só a versão aprovada fica.
5. **Arte nova (capa, cartela, letreiro) vai como imagem para aprovar antes do render.**
6. **Mostrar, não descrever:** antes/depois, folhas de quadros, a cena candidata como imagem quando ela descreve uma cena ("traga ela aqui para eu ver").
7. **Nunca cortar fala no meio:** entra no começo da frase, sai no fim da ideia, mesmo que o vídeo passe da duração (avise). Só a imagem corta no meio da fala.
8. Quando ela perguntar "por quê", explique a escolha (cor, trilha, corte) pelo objetivo da peça.

## Mapa da skill

| Preciso de… | Leia |
|---|---|
| **Decidir qual é a melhor cor para o vídeo** (diagnóstico, matriz peça → cor, color script, ética, celular, ficha de recomendação) | `references/escolher_cor.md` |
| Corrigir cor de LOG, pele, céu, verde do sertão, janelas, igualar cenas | `references/cor.md` |
| **Estilo Amigos do Bem** (o que cada tipo de vídeo e foto busca passar, linguagem do Instagram) e **regra de corte de fala** | `references/estilo_amigos_do_bem.md` |
| Montar/cortar: gancho, ordem, ritmo, cobertura, escolha de take, final | `references/edicao.md` |
| Trilha, efeitos, voz, ambiente, ducking, loudness | `references/som.md` |
| Prévia, exportação ALTA/BAIXA, nomes, pastas, passagem de projeto | `references/entrega.md` |
| Teoria completa de color grading (com fontes) | `references/ESTUDO_COLOR_GRADE.md` |
| Teoria completa de edição + método de análise de bruto | `references/ESTUDO_EDICAO_VIDEO.md` |
| O que cada script faz e como chamar | `scripts/README.md` |
| Projetos reais completos para copiar | `exemplos/` |

## Fluxo padrão de um vídeo

1. **Analisar o bruto:** transcrever (faster-whisper local, `scripts/palavras.py`), folhas de contato, medir luz/nitidez/tremor (`scripts/tremido.py`, `scripts/medir_nitidez.py`). Ficha de recomendação → aprovação.
2. **Escolher os takes:** miolo do clipe (nunca os 1,5 s iniciais nem o último 1 s), momento nítido e com luz no rosto, criança sorrindo tem prioridade. Grade não salva quadro ruim.
3. **Montar** (`scripts/montar.py` com roteiro JSON, ou um script dedicado como `exemplos/montar_reels_susuarana_v28.py`): cobertura ≤ 3,5 s, ordem real dos acontecimentos, cobertura sobre as falas.
4. **Cor:** decidir a direção antes (`references/escolher_cor.md` + `scripts/diagnostico_cor.py`, ficha de cor para ela aprovar) → LUT técnica/base aprovada em todas as cenas → igualação por cena (`scripts/igualar_cenas/`) → janelas na pessoa se precisar → conferir folha lado a lado e escopos (`scripts/escopos.py`).
5. **Som:** falas limpas e audíveis, trilha de ação sem fala / calma sob fala com cross-fade, efeito diferente em cada corte, ambiente real, ducking, −14 LUFS.
6. **Conferir antes de mandar:** rodar `scripts/conferir_falas.py` (nenhuma fala cortada no meio da palavra ou da frase — obrigatório), transcrever o áudio final (as falas certas estão lá? nenhuma fala proibida?), folha de quadros dos cortes, duração, último quadro.
7. **Prévia** → ajustes → aprovação → **VÍDEO_FINAL_BAIXA / VÍDEO_FINAL_ALTA** conforme ela pedir.

## Regras de cor em uma tela (detalhes em `references/cor.md`)

- Documental/prestação = **cor natural e crível**. Nada de look, glow, grão, two-strip, teal-orange ou troca de céu sem ela pedir. Nunca trocar o céu.
- **Um tom só no vídeo inteiro:** mesma luz de meio-tom, mesmo preto/branco, mesmo neutro levemente quente, saturação parecida. Ajuste por cena com curva só na luminância (não muda matiz), balanço limitado a ±5 %, saturação 0,85–1,15.
- Externas nunca estouradas (branco ≤ ~0,92–0,93, ombro suave). Pele verdadeira (~20–25° de matiz, medir com máscara de pele). Verde seco do sertão = oliva, não verde puro. Cores de marca (colete amarelo, logo laranja) intocadas.
- Correção local: máscara na **pessoa inteira**, passos pequenos (~5 %), sempre com antes/depois.

## Regras de edição em uma tela (detalhes em `references/edicao.md` e `references/som.md`)

- Gancho nos primeiros 1–3 s com a frase mais forte. Ordem lógica dos fatos. Uma cena por momento, sem jump cut no depoimento.
- Cobertura ~1,5–3,5 s; cena parada ~2 s; abertura/paisagem 2–3 s.
- Corte no ponto exato pedido; meça (nitidez, nível de áudio, quadros) em vez de chutar.
- Trilha alegre em prestação; em informativo: ação sem fala → calma (não emotiva) nas falas, cross-fade de ~1,2 s. Sons reais da câmera quando existirem; efeito diferente a cada corte.
- Voz sempre acima: trilha ~15–20 dB abaixo da voz sob a fala; ambiente/água abaixa sob a fala e volta depois.
