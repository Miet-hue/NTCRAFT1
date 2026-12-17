# Ilha Viva — Add-On para Minecraft Bedrock

Projeto independente para Minecraft Bedrock no Android. O objetivo é criar um mundo personalizado com uma ilha grande de relevo híbrido (natural + estilizado), três vilas, criaturas pacíficas, veículos e uma dimensão invertida.

## Estado atual

**Etapa 0 — Fundação técnica e protótipo de terreno.**

- Behavior Pack e Resource Pack separados.
- Script API estável declarada no manifesto.
- Gerador de protótipo de ilha 128 × 128 blocos, executado sob comando em um mundo de teste.
- Testes automatizados das funções de relevo e validação dos manifestos.
- Empacotamento automático em `.mcaddon` pelo GitHub Actions.

> A ilha final planejada continua sendo grande (aproximadamente 2.048 × 2.048 blocos). O gerador 128 × 128 é somente um protótipo técnico para validar o perfil do terreno e o desempenho no Android. Não representa ainda o mapa final.

## Como testar no Minecraft

1. Baixe o artefato `Ilha-Viva-mcaddon` na execução concluída do workflow.
2. Abra o arquivo `.mcaddon` no Android e importe os dois pacotes.
3. Crie um **mundo novo de teste**, preferencialmente plano, com cheats ativados.
4. Ative o Behavior Pack e o Resource Pack.
5. Entre no mundo e execute:
   `/scriptevent ilha:gerar`

O comando constrói uma ilha de demonstração ao redor da posição do jogador. **Ele substitui blocos em uma área de 128 × 128, entre Y=55 e Y=90.** Use somente em um mundo descartável de teste.

## Estrutura

- `BP/`: lógica e Script API.
- `RP/`: recursos visuais, modelos, texturas e animações.
- `docs/`: decisões técnicas e especificação do mundo.
- `tests/`: testes automatizados.
- `tools/`: validação e empacotamento.

## Direção de arte e mundo

- Ilha grande e arredondada, cercada por oceano.
- Relevo híbrido: geografia orgânica com silhuetas e pontos de interesse estilizados.
- Costa e vila pesqueira; região central e vila mineiradora; montanhas e vila montanhosa.
- Clima regional, aldeões com roupas por vila e animais alienígenas pacíficos.
- Barcos, carros e planadores.
- Dimensão invertida escura, com áreas seguras, minérios próprios e um chefe que tenta copiar a skin do jogador mais próximo.

## Desenvolvimento

A versão da Script API é fixada no manifesto em uma versão estável. A compatibilidade com a versão exata instalada pela Play Store deverá ser confirmada importando e executando o pacote no dispositivo Android; a compilação automatizada não substitui esse teste real.
