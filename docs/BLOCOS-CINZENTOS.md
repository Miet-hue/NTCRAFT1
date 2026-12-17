# Blocos cinzentos do Mundo Invertido

O pacote agora gera dez blocos personalizados monocromáticos: pedra, terra, grama, areia, madeira, deepslate, tufo, basalto, cascalho e tijolos de deepslate.

- As texturas PNG 16×16 são geradas deterministicamente por `tools/generate_inverted_pack.py`, usando somente a biblioteca padrão do Python.
- A grama possui faces superior, laterais e inferior próprias.
- As definições são geradas em `BP/blocks/`; o atlas e as texturas são gerados em `RP/textures/`.
- O construtor da caverna usa as variantes cinzentas no piso, subsolo, paredes e teto. Os cristais de ametista permanecem como contraste.
- O workflow gera os arquivos antes da validação e do empacotamento.

O marcador da caverna foi atualizado para que mundos que já tenham a primeira sala construída possam reconstruí-la com os novos blocos na próxima entrada. Isso ainda exige teste visual e funcional no Minecraft Bedrock Android.
