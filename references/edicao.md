# Edição — montagem, ritmo e escolha de cenas

Teoria completa e o modelo da ficha: `ESTUDO_EDICAO_VIDEO.md`. Aqui, o que ela aprovou e reprovou.

## 1. Antes de editar

- Pedido de vídeo novo → **primeira resposta é a proposta em texto** (partes, gancho, estilo), sem ferramentas pesadas. Ela parou um trabalho: "antes de fazer qualquer coisa, me diga o que está pensando".
- Ficha de recomendação (9 campos): o que o material tem, linha/história, estilo, gancho (2–3 opções), estrutura cena a cena, ritmo e duração, trilha e som, cor e motivo emocional, riscos. Cada item justificado ("conforme o estudo…").
- Checklist do bruto: transcrever tudo (Whisper local, grátis — nunca transcrição paga sem ela autorizar), folhas de contato, luz, som, ética/dignidade.

## 2. Escolha de takes

- Melhores ângulos e enquadramentos; **criança sorrindo tem prioridade**; drone só as melhores (e só se existir).
- **Miolo do clipe:** nunca entrar nos primeiros ~1,5 s nem sair no último ~1 s (liga/desliga treme). Coberturas passam por estabilização (vidstab).
- Só cena nítida: medir nitidez (variância do Laplaciano) e tremor antes. Escolher o momento com sol no rosto e foco.
- Momento exato de uma ação ("quando ele gira a chave", "quando a roda passa de frente", "quando o foco vai para o caminhão"): **medir** — nível do áudio da câmera, nitidez quadro a quadro de uma região, folha a 4–10 fps — e cortar no quadro certo. Ex.: fim do Susuarana no pico de nitidez do caminhão (só 3 quadros nítidos; os 2 últimos desfocados foram removidos).
- Cena descrita por ela = cena exata. Procure nas folhas de contato; em dúvida, **mande a imagem das candidatas (A, B, C…) e pergunte**.
- Revise as bordas quadro a quadro: braço entrando, boné de outra marca, intruso. Corte antes ou feche o quadro.
- Enquadramento: brutos 1080p amolecem acima de ~50 % de zoom; 4K aguenta mais. Pedido de "fechar": mande 2–3 porcentagens.

## 3. Estrutura

**Prestação de contas (aprovada):** abre no depoimento (lower third "NOME / VOLUNTÁRIA AMIGOS DO BEM", com acento), coberturas seguindo a fala na ordem real: caminhão → voluntário com o produto → produto parado → levando para a casa → entrando → chegando no cômodo → instalando → pessoa falando → detalhe do logo → uso (crianças). Produto/logo da empresa sempre à vista; nenhuma outra marca. Final: uma cena só antes da cartela branca com o LOGO ("AGRADECEMOS AOS AMIGOS DA [logo] POR NOS AJUDAR A TRANSFORMAR VIDAS"), dissolve 1 s, depois cartela Amigos do Bem. Cartela nunca antes de a fala terminar (respiro 0,6–0,7 s medido pelo nível do áudio).

**Capa:** o vídeo começa com uma capa no **1º quadro só** (miniatura), corte seco para o vídeo; nunca preto. Arte aprovada antes do render.

**Reels informativo (Susuarana, aprovado v28, 39 s, 16:9):** gancho com a frase forte de um morador → ação (chave na ignição com som do motor, pipa saindo, estrada, motorista, visão dele, pipas subindo) → chegada no povoado com a fala do morador por cima → falas da mãe com cobertura de água → virada (jato de água, "Vida. A água é tudo.") → criança agradecendo → final no menino de costas olhando o caminhão, cortando quando o foco chega ao caminhão. Sem cartela, sem texto de lugar, sem drone. Ver `exemplos/montar_reels_susuarana_v28.py`.

## 4. Ritmo

- Nenhuma cena > 4 s. **Cobertura ≤ 3,5 s** (4 s e 3,5 s já foram "muito longas"; ficou 2,0 s). Cena parada ~2 s. Abertura/paisagem 2–3 s. Mínimo ~1,5 s (0,7 s é "muito rápido").
- Tirou uma cena? As vizinhas ficam no tempo normal ("não deixe as cenas mais longas"); o vídeo encurta. Para manter a sincronia, tire uma repetição/pausa da fala embaixo de uma cobertura.
- Duração pedida (ex.: 43–45 s, depois "arredonda para 40") é meta; avise quando sair da faixa.
- Respiro curto entre fala e próxima ação (≤ 0,5 s).

## 5. Fala

- **Regra nº 1: frase inteira sempre.** Ela reprovou fala cortada no meio ("perde o contexto e fica muito feio"). Passo a passo em `estilo_amigos_do_bem.md` §5; checar com `scripts/conferir_falas.py` antes de mandar.
- Depoimento sem jump cut nem interpolação (minterpolate ficou "muito estranho"); emenda coberta por cobertura.
- Cortar hesitações ("ã") — transcreva o trecho isolado; se o Whisper não acha palavra, é hesitação.
- Fala fraca/incompleta/indesejada sai ("não gosto dessa fala ganhar presente"); buscar fala mais impactante transcrevendo o take todo. Falas de terceiros duvidosas: mande versões com e sem.
- Várias falas curtas juntas (ex.: dois "Obrigado") podem ser aproximadas; coloque a fala sobre a cena que ela indicar, com o atraso pedido.
- Fala da equipe (voluntária perguntando) sai; tirar inclusive palavras soltas entre as falas boas ("O quê?").
- Cobertura por cima das falas — não ficar só no rosto.
- **Confira o áudio final transcrevendo** (faster-whisper medium int8) cada trecho de fala: a frase certa está lá, nenhuma fala proibida voltou.

## 6. Trabalho em versões

- Script de montagem reproduzível (SEG + colocações de áudio), cache de segmentos por hash (só re-renderiza o que mudou).
- Cada versão: renderizar → folha de quadros dos cortes alterados → transcrição das falas alteradas → apagar a prévia anterior → mandar.
- Ao final, deixar um documento de passagem (`LEIA_PRIMEIRO_…md` + `AGENTS.md`) com linha do tempo, áudio, cor, regras e pendências, e uma cópia congelada do script da versão aprovada.
