# Vilas da Ilha Viva

As três vilas são gravadas diretamente no mundo .mcworld pelo construtor de chunks. O jogador não precisa executar comandos nem acionar um construtor para encontrá-las.

| Vila | Centro X/Z | Cota estrutural | Identidade |
|---|---:|---:|---|
| Pesqueira | -650 / 350 | Y=68 | Areia, madeira clara, mercado, farol e píer |
| Mineiradora | 500 / 250 | Y=78 | Pedra, madeira escura, depósito, fundição e mina |
| Montanhosa | -250 / -620 | Y=94 | Pedra, abeto, observatório e portal arquitetônico |

A mina convencional permanece acessível no Overworld. Um portal separado fica próximo de X=460, Z=258; ao se aproximar dele, o jogador é levado automaticamente ao Mundo Invertido.

## Proteções do construtor complementar

O construtor de estruturas em runtime mantém lotes limitados por tick, ticking areas temporárias com remoção garantida, marcadores persistentes contra reconstrução e bloqueio de construções concorrentes por vila e por jogador. Esse construtor é complementar; não é requisito para as vilas pré-construídas.

## Limitações

As estruturas atuais usam blocos vanilla e ainda não incluem aldeões, profissões, rotinas, interiores mobiliados completos ou economia. O ajuste fino de fundações ao relevo precisa ser confirmado visualmente no Bedrock Android.
