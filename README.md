# Ilha Viva — Mundo personalizado para Minecraft Bedrock

Projeto para Minecraft Bedrock Android. A entrega principal será um mundo completo (.mcworld) com Behavior Pack e Resource Pack integrados. O .mcaddon será complementar para distribuição e atualização dos pacotes.

## Estado real

O repositório contém a fundação dos pacotes e um protótipo experimental de terreno 128 × 128. **Ainda não contém a ilha final, as três vilas construídas, os modelos visuais nem um mundo Bedrock salvo pronto para jogar.**

O layout aprovado da ilha de 2.048 × 2.048 blocos está em world/ilha-viva-world.json. Ele reserva as áreas das vilas pesqueira, mineiradora e montanhosa e as zonas de exploração. Coordenadas planejadas não significam que o terreno já foi gerado.

## Arquitetura do mundo

- BP/: scripts e comportamento.
- RP/: recursos visuais, modelos, texturas e animações.
- world/: especificação declarativa do mapa e das regiões.
- tools/build_world.py: integra BP/RP a uma pasta de mundo Bedrock exportada e cria um .mcworld.
- tools/package_addon.py: cria o .mcaddon complementar.
- docs/ARQUITETURA-MUNDO.md: detalhes e limites do empacotamento.

O montador de .mcworld exige um mundo Bedrock real contendo level.dat e db/. Ele não fabrica banco LevelDB nem finge que um ZIP é um mundo válido.

## Montar um .mcworld

Com uma pasta de mundo Bedrock previamente exportada:

    python3 tools/build_world.py --source-world /caminho/para/mundo-bedrock --output dist/IlhaViva.mcworld

O script instala os dois pacotes no mundo, cria os manifestos de ativação e verifica a estrutura ZIP. Isso ainda não substitui a validação de abertura e jogabilidade no Minecraft Android.

## Testes locais

    npm test
    npm run validate
    python3 tools/package_addon.py

## Próximas etapas de conteúdo

1. Produzir o terreno real da ilha conforme o layout aprovado.
2. Construir as três vilas e conectar seus caminhos e pontos de interesse.
3. Implementar sistemas de sobrevivência, economia, criaturas e veículos.
4. Construir o Mundo Invertido e o chefe O Reflexo.
5. Validar importação, jogabilidade, estabilidade e desempenho no Android.
