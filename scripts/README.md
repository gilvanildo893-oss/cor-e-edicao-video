# Scripts

Python 3 + numpy (+ scipy, Pillow, OpenCV onde indicado) e ffmpeg/ffprobe no PATH. Vários têm caminhos fixos do computador da equipe — ajuste no topo do arquivo antes de usar.

## Cor
| Script | O que faz |
|---|---|
| `cor_log.py` | Conversão Canon Log 3 / Cinema Gamut → Rec.709 (BT.709 ou Wide DR) |
| `cor_basica.py` | LUT técnica + correção básica (exp, sombras, pretos, brancos, realces), `proteger_altas`, `verde_seco`, `branco_clip`, `detectar_clip`, `auto()` |
| `cor_avancada.py` | `pipeline_completo` / `gerar_lut_completo`: básica + slice por cor (sat/dens/matiz), `two_strip`, `pelicula` |
| `janelas.py` | Janelas: `elipse`, `gradiente`, `qualificar` (luz/croma, `sem_quente`), `ajustar` (gama, altas, `pele_altas`, cor, contraste local), `trackear`, `mascara_video` |
| `nos_grade.py <config.json>` | Aplica o grade nó a nó num quadro e gera a folha de cada nó |
| `render_grade.py <config> <saida> [largura] [crf]` | Renderiza o take inteiro com janelas rastreadas (TrackerMIL), 6 processos |
| `conferir_falas.py falas.json [--modelo small]` | **Obrigatório antes de mandar:** aponta palavra cortada, voz no ponto do corte, frase sem começo/fim e falta de respiro, e sugere in/out |
| `diagnostico_cor.py [--lut base.cube] video1 [video2…]` | Mede luz, estouro, pretos, temperatura, saturação, tons pele/terra, paleta e nitidez de cada cena e sugere a direção de cor |
| `escopos.py saida.png img1 [img2…]` | Waveform + vectorscope lado a lado |
| `teste_cor_avancada.py src t saida` | Comparativo de variações num quadro |
| `medir_cenas.py` | Luz e cor média das cenas |
| `igualar_cenas/medir_cor.py` | Mede p2/p50/p98, r/g, b/g, sat de cada cena do `SEG` do script de montagem → `cor_antes.json` |
| `igualar_cenas/igualar_cor.py` | Gera um `.cube` por cena (curva só de luminância, WB ±5 %, sat 0,85–1,15) → `cor_filtros.json` |
| `igualar_cenas/folha_cor.py <saida> 0/1` | Folha de contato antes (0) / depois (1) |

## Edição e conferência
| Script | O que faz |
|---|---|
| `montar.py roteiro.json` | Monta vídeo a partir de roteiro JSON: cortes, velocidade, vidstab, enquadre, cor por cena, dissolves, cartelas, overlays, ducking, compressor, loudnorm 2 passadas, `previa` |
| `graficos.py` | Lower third, cartelas brancas, títulos |
| `palavras.py` | Transcrição com faster-whisper (palavras com tempo) |
| `tremido.py` | Mede tremor ao longo do clipe (para escolher o miolo estável) |
| `medir_nitidez.py video ini dur [região]` | Nitidez quadro a quadro (achar o quadro exato de foco) |
| `realce_logo.py` | Realce do logo/produto |

## Trilha
| Script | O que faz |
|---|---|
| `analisar_trilhas.py` | Loudness/energia das trilhas candidatas |
| `loop_exato.py arquivo inicio a_min a_max b_min b_max duracao crossfade saida` | Loop do trecho escolhido com volta no meio, no compasso |
| `avaliar_loop.py`, `tempo_loop.py` | Conferem o ponto de emenda |

## Exemplos (`../exemplos`)
- `montar_reels_susuarana_v28.py` — Reels informativo completo e aprovado: SEG, zoom, máscaras, cor por cena, falas, ambiente, SFX no corte, trilhas com cross-fade, ducking, loudnorm.
- `roteiro_prestacao_exemplo.json` — roteiro aprovado de prestação de contas para o `montar.py`.
- `grade_nos_rosto_ao_sol.json`, `grade_video_agua_rastreio.json` — configs de grade nó a nó e de vídeo com rastreio.
- `lut_base_canon_clog3_aprovada.cube` — LUT base aprovada (C-Log3 → Rec.709, look natural).
