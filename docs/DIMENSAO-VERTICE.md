# Dimensão Vértice

## Acesso e retorno sem comandos

A entrada é um portal físico separado da mina convencional, construído na Vila Mineiradora. A mina continua disponível para mineração normal no Overworld. O Behavior Pack monitora a proximidade do portal e faz a transição automaticamente, sem comandos. Dentro da Dimensão Vértice, um portal de cristal leva de volta à posição de entrada; se o jogador reconectar, o retorno seguro é a mina da Vila Mineiradora.

A progressão não depende de scriptevent, tp, fog ou cheats. A atmosfera é construída com geometria, blocos e iluminação próprios.

## Dimensão

- Dimensão Bedrock personalizada **Dimensão Vértice** (ID técnico preservado: `ilha:mundo_invertido`), com geração void.
- Região explorável de 97 × 97 blocos.
- Câmara principal, corredores laterais, lago subterrâneo e arena do chefe.
- Paredes e teto de basalto/deepslate.
- Cristais luminosos, raízes, fungos, musgo bioluminescente e árvores alienígenas com copas densas.
- Construção em lotes de 96 blocos por tick e ticking area temporária.

## O Reflexo

O chefe ilha:o_reflexo possui entidade de comportamento, modelo, textura e combate corpo a corpo. Sua aparência é uma silhueta espectral original inspirada no jogador. A cópia dinâmica de uma skin arbitrária não é presumida como suportada pela Script API Bedrock e permanece uma limitação técnica separada.

## Blocos e assets

Os scripts de geração produzem blocos e texturas próprios para raízes, fungos, musgo bioluminescente, cristais sombrios, cristais luminosos e cristal do portal, além do conjunto cinzento original.

Os geradores são versionados. O workflow materializa os arquivos finais, os versiona no repositório e os inclui no .mcaddon. A validação confere entidades, geometrias, texturas, blocos e referências antes do empacotamento.

## Limitações restantes

A dimensão atual é uma primeira região explorável, não um mundo infinito. A arena e a IA do chefe precisam de testes funcionais e balanceamento no Minecraft Android. O lago ainda não possui pesca/loot próprios.
