# Fauna alienígena da Ilha Viva

A primeira leva adiciona três criaturas pacíficas originais:

| Criatura | Habitat de spawn | Identidade |
|---|---|---|
| Lumilu | Biomas com tag de floresta | Pequeno ser verde-água com brotos luminosos |
| Bolhote | Biomas com tag de praia | Criatura azul arredondada com nadadeira e crista |
| Pedrino | Biomas com tag de montanha | Criatura lilás robusta com pequenos chifres e cauda |

## Implementação
- Behavior Pack: saúde, colisão, navegação terrestre, passeio aleatório e curiosidade pelo jogador.
- Spawn rules: superfície, luz diurna e filtro por tag de bioma; aparecem em pequenos grupos.
- Resource Pack: geometria Bedrock própria, textura PNG própria, client entity, render controller, animações por ossos e controlador de estados.
- Os arquivos JSON e PNG são gerados por \`tools/generate_fauna.py\` durante o CI e antes do empacotamento.

## Limites desta primeira versão
- As criaturas são pacíficas e não podem atacar.
- Animações iniciais: idle com respiração/balanço suave e caminhada com passadas coordenadas; cada espécie também movimenta seus apêndices característicos. Ainda não há domesticação, reprodução, alimentação, drops ou sons exclusivos.
- A distribuição por habitat depende das tags de bioma existentes no mundo. O mapa final ainda precisa implementar os biomas planejados para garantir a distribuição precisa na ilha.
- O CI valida estrutura, referências e geração dos assets; somente a importação e observação no Minecraft Android confirma renderização e comportamento dentro do jogo.

## Animação
As animações são geradas em `RP/animations/`. O controlador compartilhado `RP/animation_controllers/fauna.animation_controllers.json` alterna entre `idle` e `walk` usando `query.modified_move_speed`. Lumilu movimenta os brotos, Bolhote a nadadeira/crista e Pedrino a cauda/chifres. Timing e poses precisam de confirmação visual no Bedrock.
