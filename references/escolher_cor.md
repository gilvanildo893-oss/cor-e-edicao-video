# Como escolher a cor certa para cada vídeo

Estudo de 17/12/2026 (20 min): como coloristas profissionais decidem o look, aplicado ao material e às aprovações da Bruna. Use isto ANTES de corrigir: o objetivo é chegar com **uma recomendação de cor justificada**, não com um filtro.

## 1. Princípio

A cor certa é a que faz o público **sentir o que a peça precisa**, sem mentir sobre o que foi filmado.
- Os coloristas começam pela emoção, não pelo ajuste técnico. Um bom briefing pede "medo", não "mais escuro". A pergunta a fazer é "o que o público deve sentir?", e não "quero azul / mais saturação" (Mixing Light, Frame.io).
- O diretor de fotografia lê o roteiro e resume cada cena na **ideia emocional central**, depois junta isso num lookbook e num **color script** (o mapa de cor dos atos, como a Pixar faz) (ASC, TED).
- Paleta neutra comunica história honesta e realista, por isso documentário tende ao equilíbrio neutro. Tons quentes aproximam o público das pessoas; tons frios criam distância (Noam Kroll, No Film School).
- **Associação cor-emoção não é universal.** Depende do contexto e da cultura (estudo MDPI *Sensors* 2026). Por isso a regra é testar no material e mostrar antes/depois, nunca aplicar uma fórmula cega.
- Para filme baseado na realidade, os coloristas falam em **"naturalismo elevado"** (Billy Hobson, Harbor): manter as cores reais e a textura, cuidar da pele e das altas, deixar a marca exata e não estilizar.

## 2. As 7 perguntas do diagnóstico

Responda por escrito antes de mexer:

1. **Que peça é e para quê?** Prestação de contas, informativo/denúncia, depoimento, campanha institucional, evento/lazer, peça artística.
2. **O que o público deve sentir, ato por ato?** Exemplo: tensão, depois urgência, depois alívio, depois esperança. Isso vira o color script.
3. **Onde vai passar?** Reels/celular (compressão forte, tela pequena, sol na tela), YouTube, telão ou TV.
4. **O que tem em cena?** Pele (de quem, sob que luz), cor de marca (colete amarelo, logo laranja, produto), céu, água, verde ou terra do sertão.
5. **Como é a luz do material?** Sol duro do meio-dia, contraluz, sombra, interior, luz mista. Se há estouro ou pretos leitosos. Rodar `scripts/diagnostico_cor.py`.
6. **As cenas estão parecidas entre si?** Se não estão, **igualar vem antes de qualquer estilo** (`igualar_cenas/`).
7. **O que ela já aprovou para algo parecido?** As regras aprovadas valem acima do estudo (ver `cor.md`).

## 3. Matriz: tipo de peça → família de cor

| Peça | Emoção | Família de cor | Números de partida |
|---|---|---|---|
| **Prestação de contas** (doação entregue) | alegria, gratidão, confiança | naturalismo elevado, neutro levemente quente, limpo e claro | meio-tom 0,55–0,62, preto 0,02–0,03, branco ≤ 0,93, sat ×0,95–1,05, pele 20–25°, marca exata |
| **Informativo/denúncia** (seca, falta d'água) → solução | gravidade sem miséria, depois alívio e esperança | naturalismo com a luz dura do sertão: terra e oliva contidas, **a água/o azul como cor mais viva** | contraste médio-alto, sat ×0,9–1,0 na parte do problema e +3–5 % de calor/sat na virada; nunca dessaturar até virar "pena" |
| **Depoimento emocional** | proximidade, verdade | pele em primeiro lugar, contraste suave, preto aberto | preto 0,03–0,05, janela no rosto (rosto o ponto mais iluminado), leve calor, sat da pele ~0,88 |
| **Institucional / campanha** | orgulho, credibilidade | naturalismo elevado mais polido: brilho, pele luminosa, marca exata | meio-tom 0,58–0,65, contraste médio, sem look |
| **Evento / lazer** (parque, festa) | alegria, energia | vibrante e solar: céu azul, cores vivas | sat ×1,05–1,15 (proteger pele), meio-tom alto |
| **Peça artística / época / campanha de clima** | nostalgia, mistério | look permitido: película, two-strip, moody | só com o pedido dela e onde combina (sem cor de marca em cena) |

## 4. Color script: variar sem quebrar o "tom só"

- Ela exige **um tom só no vídeo inteiro**. O color script, então, varia **pouco** (±3–5 % de calor/sat/brilho) e **por ato**, nunca de uma cena para a outra.
- Faça a variação com uma camada global por ato, em cima da igualação: primeiro todas as cenas iguais, depois um leve deslocamento no ato.
- Exemplo (Susuarana): viagem e problema neutros e secos; a virada com água pode ganhar +3 % de calor e de brilho. Não foi feito na versão aprovada: é uma opção para propor, não para aplicar sozinho.

## 5. Ética e dignidade (organização social)

- Guias de comunicação ética (Dóchas, Bond, GlobalGiving) pedem imagens que mostrem **dignidade e esperança**, com as pessoas como protagonistas, e pedem evitar a "pornografia da pobreza" (imagem feita para dar pena).
- Na cor isso significa:
  - nunca escurecer, dessaturar ou esfriar o material para dramatizar a pobreza;
  - pessoas bem iluminadas e nítidas;
  - pele verdadeira, sem "acinzentar" peles negras e pardas — LUTs padrão às vezes favorecem peles claras e distorcem as escuras (Paul Harrison, Residence Pictures). Confira cada tom de pele.
- A dureza do sertão vem da **luz verdadeira** (sol duro, terra seca), não de um filtro triste.

## 6. Celular e Reels

- A compressão do Instagram/TikTok **esmaga as sombras e cria faixas (banding)**. Evite preto esmagado e look matte/lavado: no celular fica "barrento" (guias Filmora, Imagen).
- Proteja as altas (céu, roupa branca) e use um pouco de contraste local para manter a imagem nítida na tela pequena.
- Meio-tom um pouco mais alto que no cinema (0,55–0,62), porque o celular costuma ser visto na rua.
- **Confira num celular** antes de entregar.

## 7. Harmonia de cor: use a que o lugar já tem

- O sertão já é uma paleta **análoga quente**: terra, ocre, oliva, pele. O contraste natural é o **azul** (céu, água, caixas d'água), que é o complementar.
- Para dar separação, valorize esse azul como está. Não imponha teal-orange: ele empurra a terra para laranja e o céu para ciano, e deixa a cena falsa (foi o erro da 1ª tentativa no Susuarana).
- Cor de marca (amarelo do colete, laranja do logo) é âncora: a harmonia se monta em volta dela, sem alterá-la.

## 8. Ordem de trabalho do colorista

1. Assistir ao corte inteiro antes de corrigir e pedir referências (os coloristas pedem antes da sessão para não haver surpresa).
2. Escolher a **cena herói**: a melhor luz e a pele mais importante. Gradear essa cena primeiro.
3. Igualar todas as outras a ela (`igualar_cenas/`), conferindo a folha lado a lado.
4. Aplicar o color script por ato, se houver.
5. Conferir escopos, pele com máscara de rosto e o resultado no celular.

## 9. Como apresentar a recomendação para ela

Use a ficha curta abaixo, com no máximo 2 ou 3 opções, cada uma com quadro antes/depois:

```
COR RECOMENDADA — <projeto>
Peça / emoção:      <ex.: informativo; gravidade → esperança>
Material:           <ex.: sol duro, cenas com brilho de 0,16 a 0,86, pretos leitosos, azul da água presente>
Direção:            <ex.: naturalismo do sertão, neutro levemente quente, um tom só, água como cor mais viva>
Números:            <meio-tom, preto, branco, temperatura, sat, pele>
Por que é a melhor: <3 frases: emoção que causa / verdade do lugar / para onde leva o olho>
O que NÃO faria:    <ex.: teal-orange, dessaturar para dar pena, trocar o céu>
```

## 10. Exemplo resolvido: Reels Susuarana (aprovado com elogio)

- **Diagnóstico** (`diagnostico_cor.py` com a LUT base):
  - meio-tom variava de 0,16 a 0,86 e os pretos de 0,00 a 0,47 (caatinga leitosa);
  - r/g ia de 0,94 a 1,05 e b/g de 0,84 a 0,98;
  - paleta: terra/pele 39 %, azul 17 %, amarelo 14 %.
  - O script mandou: igualar primeiro, puxar os pretos, usar o azul como cor viva e deixar a pele mandar.
- **Peça e emoção:** informativo que vai da gravidade (água escassa) à esperança (água chegando).
- **Escolha:** naturalismo do sertão, neutro levemente quente (r/g 1,00, b/g 0,92), meio-tom externo 0,62, interiores mais escuros, preto 0,03, branco 0,93, sat ×0,85–1,15.
- **Por que ela aprovou:**
  - é crível;
  - a pele fica natural;
  - a água azul vira a cor mais viva;
  - os cortes deixam de ser percebidos.

## Fontes

- [TED — How color helps a movie tell its story](https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/)
- [ASC — Analyzing a Script](https://theasc.com/blog/shot-craft/analyzing-a-script) · [Robert Richardson on Color](https://theasc.com/articles/robert-richardson-asc-on-color)
- [British Cinematographer — The DP/colourist relationship](https://britishcinematographer.co.uk/the-dp-colourist-relationship/)
- [Mixing Light — Billy Hobson interview](https://mixinglight.com/color-grading-tutorials/billy-hobson-harbor-picture-company-interview) · [Client communication primer](https://mixinglight.com/color-grading-tutorials/client-communication-short-primer-young-colorists)
- [Frame.io — Color grading strategies for client notes](https://blog.frame.io/2021/11/15/color-grading-strategies-for-client-notes/)
- [Noam Kroll — Psychology of color grading](https://noamkroll.com/the-psychology-of-color-grading-its-emotional-impact-on-your-audience/) · [No Film School — Psychology of color in film](https://nofilmschool.com/Film-color-theory-and-color-schemes)
- [Appalachian State — complementary grades and mood (tese)](https://appstate.figshare.com/articles/thesis/Color_Grading_In_Film_How_Complementary_Colors_Affect_An_Audience_s_Perception_Of_Mood/29863010)
- [Televisual — Paul Harrison sobre naturalismo e pele](https://www.televisual.com/?p=47015)
- [Dóchas — Guide to Ethical Communications](https://dochas.ie/?p=1354) · [Bond — Ethical guidelines](https://www.bond.org.uk/wp-content/uploads/2022/03/bond-ethical-guidelines-for-collection-and-use-of-content.pdf) · [GlobalGiving — Avoid stereotypes in nonprofit video](https://www.globalgiving.org/learn/listicle/how-to-avoid-stereotypes-in-nonprofit-video/)
- [Imagen — color grading mistakes for social clips](https://imagen-ai.com/valuable-tips/common-video-color-grading-mistakes-for-social-clips/)
- [CineD — film color schemes](https://www.cined.com/film-color-schemes-cinematic-color-design/) · [No Film School — analogous colors](https://nofilmschool.com/analogous-colors-explained)
- [UnB — Ronald Souza de Jesus: luz e sombra no sertão do cinema (2015)](https://repositorio.unb.br/bitstream/10482/19633/1/2015_RonaldSouzadeJesus.pdf)
