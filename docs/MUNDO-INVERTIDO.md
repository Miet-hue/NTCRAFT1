# Mundo Invertido — primeira câmara e atmosfera

## Câmara atual

- Câmara de 33 × 33 blocos com paredes e teto de basalto/deepslate.
- Piso irregular de deepslate e tuff, com manchas de basalto e cascalho.
- Lago subterrâneo, seis depósitos de ametista iluminados, estalactites e vegetação alienígena provisória.
- Construção em lotes de 96 blocos por tick; ticking area temporária mantém os chunks carregados.
- O jogador só é teleportado depois que a sala termina de ser construída.

## Atmosfera do Resource Pack

O arquivo `RP/fogs/inverted_world.json` define a névoa própria `ilha:nevoa_invertida`:

- Ar: névoa violeta-escura, começa perto do jogador e fecha a visão a 34 blocos.
- Clima: camada mais densa e escura.
- Água: névoa roxo-profunda com alcance menor para dar leitura de lago subterrâneo.

Na entrada, o script aplica a névoa ao jogador com `/fog push`; na saída, remove apenas a camada identificada por `ilha_invertido`, sem limpar outras névoas do jogador.

**Requisito de jogo:** a documentação oficial do comando `/fog` marca o comando como exigindo cheats/permissão de Game Directors. Se a permissão estiver desativada, a caverna continua acessível, mas a névoa personalizada não será aplicada; o script avisa o jogador em vez de bloquear a entrada.

## Limitações conhecidas

- Esta é a primeira sala explorável, não a dimensão inteira.
- Os blocos ainda são vanilla; cristais e vegetação ainda não têm modelos/texturas próprios.
- O lago ainda não tem pesca, loot ou criaturas.
- O chefe O Reflexo ainda não foi implementado.
- Testes automatizados validam JSON, integração prevista e estrutura do pacote; não substituem teste dentro do Minecraft Android.
