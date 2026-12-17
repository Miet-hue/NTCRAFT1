# Arquitetura de entrega do mundo Ilha Viva

## Decisão

A entrega principal é um mundo Minecraft Bedrock (.mcworld) já associado ao Behavior Pack e ao Resource Pack. O .mcaddon permanece como distribuição complementar dos pacotes.

## Por que não gerar LevelDB artificialmente

Um mundo Bedrock salvo contém level.dat e banco LevelDB em db/. Criar um ZIP com nomes de arquivos plausíveis não cria um mundo válido. O pipeline só aceita uma pasta de mundo realmente exportada pelo Bedrock e falha explicitamente se esses componentes não existirem.

## Contrato de montagem

world/ilha-viva-world.json é a especificação declarativa da ilha de 2.048 × 2.048 blocos e reserva a posição relativa das três vilas e das zonas de exploração.

tools/build_world.py:
1. recebe uma pasta de mundo Bedrock exportado;
2. verifica level.dat e db/;
3. copia BP e RP para dentro do mundo;
4. grava world_behavior_packs.json e world_resource_packs.json com UUIDs e versões lidos dos manifestos;
5. gera dist/IlhaViva.mcworld;
6. verifica os arquivos obrigatórios e a integridade ZIP.

O empacotador não declara que o mundo está jogável só porque o ZIP foi criado. A validade do banco, a geração do terreno e o carregamento no cliente Minecraft Android continuam sendo validações distintas.

## Construção do mapa

As coordenadas no JSON são reservas de layout, não terreno já construído. A geração real do mapa precisa escrever chunks em um mundo Bedrock válido por uma ferramenta compatível ou por edição no próprio Bedrock. A dimensão alternativa e o comportamento de entidades também dependem da compatibilidade da versão instalada.

## Uso

    python3 tools/build_world.py --source-world /caminho/para/mundo-bedrock --output dist/IlhaViva.mcworld

Não use uma pasta vazia nem arquivos fictícios como mundo-base.
