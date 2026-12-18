# O Reflexo — dublagem e eventos

## Fonte de áudio
- Original: gravação WAV de 2m56s, preservada na Biblioteca.
- Pacote derivado: 27 cortes WAV e 27 cortes OGG Vorbis.
- Os intervalos de cada corte estão registrados em `indice_falas.csv`.
- Os nomes `fala_01` a `fala_27` foram associados pela ordem do roteiro usado na geração.

## Mapa de eventos
O mapa executável está em `BP/scripts/boss/reflection-audio-map.js`.

| Grupo | Trechos | Evento |
|---|---:|---|
| Despertar | 01–04 | Surgimento do chefe |
| Caçada | 05–08 | Entrada na segunda fase |
| Ruptura | 09–12 | Entrada na terceira fase |
| Fúria final | 13–16 | Entrada na fase final |
| Combate | 17–22 | Provocações, golpe, perseguição, teleporte e bafo |
| Derrota | 23–27 | Morte do chefe |

## Caminho previsto no Resource Pack
Os OGG devem ficar em `RP/sounds/o_reflexo/fala_01.ogg` até `fala_27.ogg`.
Os IDs previstos são `ilha.o_reflexo.fala_01` até `ilha.o_reflexo.fala_27`.

## Estado desta etapa
Esta alteração registra e testa o mapeamento dos 27 cortes. A integração runtime e o registro dos sons só devem ser ativados junto com os arquivos OGG no Resource Pack; não apontar o jogo para arquivos ainda ausentes.
