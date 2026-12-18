# Animações

O pacote mantém o controlador vanilla do jogador Bedrock e acrescenta um controlador contextual próprio para o jogador padrão (`minecraft:player`).

Animações integradas: idle (respiração sutil), caminhada, corrida, salto e agachamento. Os arquivos ficam em `player.animation.json` e `player.animation_controllers.json`. A integração foi baseada no `player.entity.json` oficial do repositório Mojang/bedrock-samples para preservar geometria, renderização, itens, armaduras e controladores vanilla.

A validação automatizada verifica os vínculos JSON; a confirmação visual final ainda depende de abrir o mundo no Minecraft Bedrock.
