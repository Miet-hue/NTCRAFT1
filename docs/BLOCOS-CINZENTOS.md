# Paleta expandida do Mundo Invertido

A paleta passa a conter 17 blocos personalizados em tons de cinza: pedra, terra, grama, areia, tábuas, deepslate, tufo, basalto, cascalho, tijolos de deepslate, tronco, pedregulho, tijolos de pedra, pedra musgosa, folhas, argila e neve.

- Texturas PNG 16×16 são geradas deterministicamente por `tools/generate_inverted_pack.py`, sem dependências externas.
- Grama e tronco possuem materiais direcionais para diferenciar topo, base e laterais.
- A caverna usa pedregulho, tijolos de pedra e pedra musgosa nas paredes e piso.
- Foram adicionadas três árvores pálidas de troncos cinzentos e copas cinzentas, fora do centro de chegada.
- Ametistas permanecem como contraste visual.
- O workflow gera as definições e texturas antes da validação e do empacotamento.

O marcador de construção foi atualizado para reconstruir a sala em mundos que já possuíam a versão anterior. A aparência e a estabilidade ainda precisam ser confirmadas no Minecraft Bedrock Android.
