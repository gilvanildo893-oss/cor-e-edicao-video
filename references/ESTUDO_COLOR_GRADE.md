# Caderno de estudo: color grading profissional (15/12/2026, 17:00 às 17:10)

## 1. Ordem de trabalho (o que todo colorista faz igual)
1. **Gerenciamento de cor primeiro.** Converter o LOG com a transformação certa (CST/LUT técnica). Cullen Kelly diz que isso resolve de 60 a 70% dos problemas.
2. **Exposição antes de cor.** O waveform se lê de cima para baixo: altas, médios e sombras.
3. **Razão de contraste.** Use contraste com pivô. Se o contraste já veio alto da câmera, o grade é conservador; se veio baixo, adicione.
4. **Balanço** com o offset e o parade, partindo de áreas neutras. Uma dominante de cor da câmera quase sempre é de ganho, então se corrige nas altas.
5. **Pele** pelo vetorscópio, na linha de pele. Use a ferramenta mais larga que resolver, nesta ordem: primária, curvas, hue×hue e, por último, qualificador. A meta é neutralizar, não pintar por número.
6. **Secundárias:** um nó por objetivo (céu, pele, vinheta, fundo).
7. **Look:** um nó único, no fim da cadeia. Nunca mexa no look por causa de um plano só. Ele precisa melhorar pelo menos 80% dos planos.
8. **Textura** (grão e halação), sentida e não vista. Por exemplo, grão com opacidade em torno de 30%.

## 2. O que separa "cinema" de "vídeo"
- **Roll-off:** meio-tom com contraste e pontas comprimidas (curva com ombro e pé). Não baixe o ganho para salvar as altas, porque isso abaixa tudo. Proteja o meio da curva com pontos e comprima só as pontas. Aplique o roll-off depois do contraste, senão as altas estouram de novo.
- **Contorno, não extremos:** a diferença está na viagem tonal entre o preto e o branco, não em esmagar as pontas.
- **Separação, não saturação:** use split-tone (sombra fria, alta quente) em vez de subir a saturação global.
- **Densidade:** cor de filme fica mais escura quando satura. A saturação digital clareia a cor e fica com cara de néon. Satura e baixa a luma (saturação subtrativa).
- **Saturação por luma:** dessature as altas (cerca de 0,8 na curva Lum×Sat) e um pouco as sombras.
- **Low-con:** some de 5 a 8% de saturação para cada 10% de contraste a menos. É "low-con, não no-con".
- **High-con:** compense com menos saturação, porque o contraste satura.

## 3. Por situação de luz
| Cena | Abordagem |
|---|---|
| Sol duro do meio-dia (sertão) | O contraste já vem alto, então o grade é conservador. Use curva S suave em vez do slider de contraste. Dessature os amarelos do chão, que espalham calor no quadro. A pele estourada vai para o amarelo: tire saturação só nas altas da pele. |
| Contraluz com céu estourado | Proteja primeiro o sujeito, depois o fundo. Teste o "negativo" jogando o offset todo para a esquerda: o que continuar chapado está perdido. Para o céu, use gradiente no topo com suavidade alta + qualificador de luma (fora postes e folhas) + um toque de azul + gama levemente quente. Se o céu inteiro estourou, a saída profissional é trocar o céu (VFX), e isso não serve para prestação de contas. |
| Interior escuro / luz de janela | Offset para a direita, contraste suave, um pouco de saturação e redução de ruído leve. Com luz mista, escolha uma fonte como referência (a luz do dia, por volta de 5600 K) e corrija a outra com um qualificador que deixe a pele de fora. |
| Nublado | A luz é fria e chapada: corrija a dominante fria e devolva o contraste. |
| Golden hour | Altas douradas e sombras levemente frias. Cuidado com o calor global, que deixa a pele laranja. |
| Noite | Defina primeiro a base (tungstênio ou luar) e trate a outra fonte como contraste intencional. |
| Água | O azul satura demais e fica "elétrico": tire saturação do azul ou use hue×hue só na água. Baixe as altas para manter os reflexos e dê contraste local em vez de matiz. |
| Vegetação | A verde digital fica melhor um pouco puxada para o azul e mais escura. O verde seco vai para o oliva, ajustado no canal amarelo. O céu digital tende ao ciano: afaste-o do verde. Não empurre para a "cor de memória" (grama mais verde, céu mais azul). |

## 4. Por estilo de vídeo
| Estilo | Look |
|---|---|
| Depoimento / institucional | O mais natural e neutro: primária limpa, pele na linha e vinheta invisível. |
| Documentário / ONG / prestação | Naturalista, realça as cores que já existem. Pele quente e natural, contraste comedido, sem preto levantado. Mudanças de grade podem marcar viradas emocionais. Look gasto e dessaturado só para urgência (pobreza, seca), e com cuidado. |
| Comercial | Mais ousado e saturado, com o produto e as pessoas convidativos. |
| Casamento | Quente, nostálgico, com filme dourado e grão leve. |
| Clipe musical | O mais estilizado (cross-process, saturação alta). |
| Redes sociais | A plataforma recomprime o vídeo, então julgue o grade no arquivo exportado. Grade cinematográfico demais pode parecer anúncio. |

## 5. Emoção
- O eixo quente/frio é a alavanca mais forte. Quente acolhe e traz nostalgia; frio é clínico e cru. Aplique com moderação.
- Saturação alta expande o mundo. Dessaturar foca no personagem.
- Contraste alto traz tensão; baixo, com altas suaves, é sonho.
- Escolha uma família de cor dominante, porque mão pesada fica artificial.
- **Empatia sem "aconchego"** (o pedido dela para o MVI_1889): pele natural e verdadeira, calor contido (não dourado), sombras levemente frias e dessaturadas, o rosto relevado por janela sutil e o resto um pouco mais baixo.

## 6. Janelas e relight
- Uma janela motivada (onde a luz já bate) relevando o rosto em +0,2 a 0,3 stop, com borda muito suave. Escureça um pouco o nó anterior e rastreie a janela.
- Vinheta: se der para perceber, está errada. Escura demais tira o foco.
- Desfoque de fundo: janela invertida com blur de 10 a 15%, não mais.
- Qualificador: defina a faixa à mão começando pela luma, porque o conta-gotas fecha demais. Use denoise e clean black para a borda não escurecer.

## 7. Erros clássicos
- Pele laranja (LUT ou calor global).
- Teal/orange com as sombras não neutralizadas.
- Preto esmagado sem detalhe.
- Saturação global.
- Janela visível.
- Grade feito em um quadro só (rode o plano inteiro, o plano evolui).
- Forçar o offset até aparecer ruído.
- Grade feito só olhando o scope.

## 8. Captação (para orientar a equipe)
- Canon Log 3: base ISO 800. Exponha pelo waveform, não pela tela.
- Quem fotografa disse que expõe "para a direita" para proteger as altas, desde que não estoure.
- Em contraluz, proteja o céu e use rebatedor no rosto. Paredes claras e areia servem de rebatedor natural.
- Em LOG, céu e parede branca mostram banding e ruído se o contraste subir demais.

## 9. O que aplico no meu pipeline (cor_basica / janelas / nos_grade)
- **Já fazemos:** LUT técnica → n1 exposição/contraste com pivô → n2 janelas → n3 balanço → n4 color_slice → n5 película.
- **Falta, e vale incluir:**
  - (a) roll-off com ombro e pé na curva, em vez de baixar as altas;
  - (b) curva Lum×Sat (dessaturar as altas em cerca de 0,8);
  - (c) saturação subtrativa (satura e baixa a luma);
  - (d) split-tone por curvas;
  - (e) grão com opacidade em torno de 30% e leve blur antes;
  - (f) look num nó fixo aplicado ao vídeo todo, com correção por plano antes dele;
  - (g) conferir pele pelo vetorscópio (ângulo da linha de pele).

## Fontes
- frame.io (Cullen Kelly): [rolloff](https://blog.frame.io/2024/09/16/what-is-rolloff-a-pro-colorist-explains/), [pele](https://blog.frame.io/2020/10/05/skin-tones-in-davinci-resolve/), [razão de contraste](https://blog.frame.io/2023/07/24/how-professional-colorists-look-at-image-contrast-ratio/), [looks de contraste](https://blog.frame.io/2020/03/02/crafting-style-using-contrast-looks/), [grão](https://blog.frame.io/2023/08/14/how-a-pro-colorist-uses-film-grain/), [sub/superexposto](https://blog.frame.io/2023/10/09/how-to-grade-under-and-over-exposed-footage-images/), [curvas](https://blog.frame.io/2017/11/06/advanced-curves-techniques/)
- [No Film School: evitar o look "vídeo"](https://nofilmschool.com/how-avoid-video-color-grade) · [pele](https://nofilmschool.com/color-grading-skin-tone-secrets)
- [Noam Kroll: céu e altas](https://noamkroll.com/how-to-retain-sky-detail-highlights-when-color-grading-your-footage/) · [psicologia da cor](https://noamkroll.com/the-psychology-of-color-grading-its-emotional-impact-on-your-audience/)
- [PremiumBeat: entrevistas](https://www.premiumbeat.com/blog/tips-for-coloring-talking-head-interviews-in-davinci-resolve/) · [paisagem seca](https://www.premiumbeat.com/blog/revive-dry-landscapes-in-davinci-resolve)
- [ProVideo Coalition: film look](https://www.provideocoalition.com/film-look-two/) · [Lowepost: densidade](https://lowepost.com/forums/topic/7824-density/)
- [Canon: Canon Log](https://www.canon-europe.com/pro/stories/enhance-filmmaking-with-canon-log/) · [Mixing Light: relight com janelas](https://mixinglight.com/color-grading-tutorials/relighting-with-motivated-power-windows/)

## 10. Complemento (17:05)
- **Estrutura de nós:** use série por padrão, com uma correção por nó (facilita a revisão). Secundárias independentes vão em paralelo, porque todas recebem a mesma imagem. Use o Layer Mixer quando houver prioridade ou modo de mescla; no Resolve a camada de baixo manda. O nó outside inverte a chave de um qualificador, por exemplo pele em um nó e "tudo menos pele" no outside.
- **Pele morena/negra sem ficar acinzentada:** a pele fica cinza quando se levanta demais a sombra ou se dessatura o laranja e o vermelho. Mantenha o calor na pele mesmo esfriando o resto. Sombra teal tem que ficar fora da pele (com máscara). Contraste e dehaze pesados escurecem a pele além do real. Na curva Hue×Lum, laranja levemente mais claro faz a pele brilhar; claro demais deixa cinza. É muito relevante para o sertão.
- Fontes: [frame.io: serial/parallel/outside](https://blog.frame.io/2023/05/22/davinci-resolve-most-important-nodes-serial-parallel-outside/) · [Mixing Light: parallel e layer mixer](https://mixinglight.com/color-grading-tutorials/davinci-resolve-parallel-layer-mixer-nodes) · [DIYPhotography: pele sem laranja](https://www.diyphotography.net/?p=312750) · [HoneyBook: pele melanizada](https://www.honeybook.com/blog/how-to-edit-melanated-skin) · [Mixing Light: proteger pele com look pesado](https://mixinglight.com/color-grading-tutorials/protecting_skin_tone)
## 11. Entrega e credibilidade (17:06)
- **Gama de entrega:** o que se gradeia em 2.4 (TV) costuma parecer claro demais no YouTube e no celular. Para web, muita gente mira gama 2.2/sRGB. Teste: exportar e ver o arquivo no celular e no WhatsApp antes de aprovar. O padrão atual da casa (Rec.709 TV) fica, mas a prévia tem que ser conferida no celular.
- **Prestação de contas = credibilidade:** a maioria dos documentários é corrigida para fidelidade, não estilizada, porque estilo visível tira a objetividade. Pele é a cor de memória mais forte. Pele quente e natural humaniza ("real e próximo"). Para gerar empatia, o tratamento fica na pele e na luz do rosto, não em filtro no quadro todo.
- Fontes: [Wolfcrow: Resolve para YouTube](https://wolfcrow.com/the-best-settings-in-davinci-resolve-to-upload-your-film-to-youtube-or-vimeo/) · [frame.io: entrega mista](https://blog.frame.io/?p=9686) · [No Film School: pele](https://nofilmschool.com/color-grading-skin-tone-secrets) · [Digital Trends: colorista invisível](https://digitaltrends.com/photography/colorists-put-stamp-on-highly-charged-film-while-staying-unnoticed)
## 12. Pouca luz e drone (17:07)
- **Interior escuro / luz quente de lâmpada:** primeiro balanço (temperatura/tint) e depois o look. Calor nas 3 faixas + dessaturação = sépia. Suba a sombra com moderação e passe redução de ruído só onde precisa (janela). Movimentos pequenos e retos na roda, porque diagonal suja. Pode deixar coisa sumir na sombra.
- **Drone:** a névoa da distância achata o contraste. Use gradiente para separar céu e terra, contraste de meio-tom (não global) e vibrance em vez de saturação, que fica melhor em verde e azul. Segure o laranja (pele e telhado). Não confie só na LUT D-Log: corrija à mão.
- Fontes: [PremiumBeat: aquecer sem sépia](https://www.premiumbeat.com/blog/how-to-avoid-sepia-looks-while-warming-up-footage-in-post) · [Wolfcrow: ruído em pouca luz](https://wolfcrow.com/how-to-avoid-grain-in-low-light-shooting/) · [Tuts+: cor em drone](https://photography.tutsplus.com/tutorials/basic-color-grading-drone-video--cms-29092)
## 13. Referências em vídeo (aulas assistidas pela legenda)
- **[The Only Documentary Color Grading Tutorial You Need](https://www.youtube.com/watch?v=oVA6KQkcfeM)**
  - Árvore: CST IN (LOG → DaVinci Wide Gamut) → correção (exposição → contraste com pivô 0,336 → WB pelo gain em linear → balanço pelo offset no parade → pele só quando há pessoa → saturação em HSV) → look em paralelo → look final → CST OUT Rec.709.
  - Look: HDR wheels por zona (altas quentes, sombras quentes, pretos azuis), gradiente de +1/3 stop, curva S e azul puxado para ciano. LUT Kodak 2383 a 50%, depois refazer exposição e contraste.
  - Rosto: janela rastreada com o fundo mais escuro. Céu: qualifier de luma, altas mais baixas e mid detail mais alto. Halation suave.
  - Regra: desligue o look antes de corrigir e não passe das caixas do vetorscópio.
- **[Stop Fixing Skin With Color. Fix the Light.](https://www.youtube.com/watch?v=J_L_sFrt_co)**
  - A pele boa vem da luz do rosto (volume, fall-off e ponto de brilho), não de matiz e saturação.
  - Rosto entre 40 e 70 IRE (50–70 é o típico) e nunca chapado: tem que ter queda de luz.
  - Separe a key da pele num nó próprio. Saturação de pele: errar para menos.
  - A linha de pele é só referência; a decisão final é no olho. Pele não é de uma cor só.
- **[Restore Overexposed Sky (Jidefilms, Canon C-Log3)](https://www.youtube.com/watch?v=Read6dst_WE)**
  - Qualifier nas nuvens + janela no topo, gama e ganho para o azul, ajuste fino com Hue×Sat ou Color Warper.
  - No Studio, o Color Compressor faz a mesma coisa.
  - Destaque do sujeito: janela suave com Outside Node baixando o brilho de fora, rastreada.
  - Céu dramático só quando o projeto pede. Isso confirma o nosso caso: o MVI_1889 sem dado não tem o que recuperar.
- **[How to Color Grade Canon C-Log2 & C-Log3](https://www.youtube.com/watch?v=DMO94m8ZgYw)**
  - Árvore fixa: exposição/contraste → WB → janela no rosto com Outside → pele → CST → look.
  - Correção técnica antes da conversão. A LUT criativa começa em 0% e sobe até ficar natural.
  - Rosto: curva subindo os médios dentro da janela e médios mais baixos fora dela.
  - Pele: Mid Detail −12 para acabamento comercial.
  - Para outros clipes: copie o grade e sempre refaça o tracking.
- **Para assistir depois** (sem legenda disponível; o yt-dlp está sem runtime JS):
  - [Cullen Kelly: o nó primário](https://www.youtube.com/watch?v=a3Z0KLbmTaM)
  - [Waqas Qazi: film look](https://www.youtube.com/watch?v=2bIyEvBO-qA)
  - [Color grading na prática com Marcelo Sant'Anna (CineMasters)](https://www.youtube.com/watch?v=ORqvsVIlcD8)
  - [Color grading para diferentes estilos (PT)](https://www.youtube.com/watch?v=k-3h-MYKlG0)
  - [Tom de pele: qualificação no DaVinci (PT)](https://www.youtube.com/watch?v=QXWTjLL-Bg4)
  - [Canal do Cullen Kelly](https://www.youtube.com/c/CullenKelly)
  - TikTok: [antes/depois de grade no Resolve](https://www.tiktok.com/@theaaronchris/video/7226359534510574894)

**O que muda no meu pipeline com essas aulas:**
- Janela no rosto com o "fora" levemente mais baixo, rastreada. Já faço isso no MVI_1889 e está alinhado.
- Pele resolvida pela luz.
- Mid detail negativo leve na pele.
- Look aplicado em dose (Key 50% ou subindo a partir de 0).
- Look sempre desligado na hora de corrigir.