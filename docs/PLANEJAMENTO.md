# Planejamento técnico — Ilha Viva

## Decisões confirmadas

- Plataforma: Minecraft Bedrock para Android (Play Store).
- Formato: mundo personalizado distribuído com Behavior Pack e Resource Pack.
- Ilha: grande, aproximadamente 2.048 × 2.048 blocos na meta final.
- Estilo: híbrido — relevo orgânico natural com pontos de interesse e silhuetas estilizadas.
- Regiões: costa pesqueira, área central mineiradora e montanhas com vila própria.
- Clima: variado por região.
- Criaturas: animais alienígenas fofos e pacíficos.
- Veículos: barcos, carros e planadores.
- Economia: esmeraldas.
- Dimensão: mundo invertido escuro, com áreas seguras e minérios exclusivos, acessado pelas minas da vila montanhosa.
- Chefe: um único Reflexo que tenta reproduzir a skin do jogador mais próximo.

## Limites técnicos a validar

1. Add-Ons Bedrock não substituem livremente todo o gerador de terreno vanilla em qualquer mundo.
2. O protótipo atual constrói um terreno de demonstração por Script API em área delimitada; a geração da ilha final deverá ser feita como mundo personalizado pré-construído ou por pipeline externo de geração de mundo.
3. A cópia da skin de um jogador para uma entidade customizada não deve ser presumida possível via Script API. Precisaremos validar os mecanismos suportados pelo Bedrock e preparar uma alternativa visual caso a skin arbitrária não possa ser aplicada em runtime.
4. Veículos, dimensão customizada e entidades exigem testes no cliente Android exato antes de serem considerados concluídos.

## Etapas

1. Validar importação dos packs e geração 128×128.
2. Refinar o perfil da ilha e produzir o mundo personalizado de tamanho final.
3. Construir as três vilas e seus aldeões.
4. Adicionar criaturas pacíficas e comportamento.
5. Implementar veículos.
6. Criar dimensão invertida e minérios.
7. Implementar o chefe Reflexo.
8. Testar multiplayer, estabilidade e desempenho Android.
