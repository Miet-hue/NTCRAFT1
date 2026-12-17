# Vilas do Ilha Viva — primeira construção

## Implantação

| Vila | Centro X/Z | Cota estrutural | Identidade |
|---|---:|---:|---|
| Pesqueira | -650 / 350 | Y=68 | Areia, madeira clara e telhados azul-petróleo |
| Mineiradora | 500 / 250 | Y=78 | Colinas, pedra, madeira escura e cobre |
| Montanhosa | -250 / -620 | Y=94 | Pedra, abeto e telhados de ardósia |

## Estruturas previstas na primeira passagem

- **Pesqueira:** três casas, mercado de peixes, farol e píer de madeira.
- **Mineiradora:** três casas, depósito de minérios, fundição e entrada de mina.
- **Montanhosa:** três casas, posto de guarda, observatório e portal arquitetônico de acesso às minas.

## Execução no jogo

Com o Behavior Pack ativo e cheats habilitados:

- `/scriptevent ilha:vilas` constrói as três vilas em sequência.
- `/scriptevent ilha:vila_pesqueira` constrói somente a vila costeira.
- `/scriptevent ilha:vila_mineiradora` constrói somente a vila mineiradora.
- `/scriptevent ilha:vila_montanhosa` constrói somente a vila montanhosa.

Cada vila usa uma ticking area temporária, lotes de até 96 operações por tick e um marcador persistente para evitar reconstrução acidental. A execução é sequencial para limitar a carga no Android.

## Limitações desta passagem

- As cotas Y são âncoras de construção planejadas; a integração fina com o relevo definitivo ainda depende da materialização dos chunks da ilha.
- A primeira passagem usa blocos vanilla. Não inclui aldeões, profissões, rotinas, economia, interiores mobiliados completos, barcos funcionais ou comércio.
- A plataforma estrutural nivelada é provisória e deverá ser mesclada ao relevo final, em vez de permanecer como um tabuleiro elevado.
- A validação automatizada confirma layout e integração do código, não aparência nem desempenho no Minecraft Android.
