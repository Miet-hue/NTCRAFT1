# Ilha Viva — Minecraft Bedrock

Projeto de mundo/add-on para Minecraft Bedrock, com uma ilha oceânica, três vilas temáticas e a dimensão alternativa Mundo Invertido.

## Estado da fundação
- Layout de mundo planejado para 2048 × 2048 blocos.
- Gerador determinístico de heightfield intermediário.
- Três layouts de vilas e construção procedural por lotes.
- Dimensão Mundo Invertido com primeira caverna explorável e névoa própria.
- Paleta de 17 blocos cinzentos personalizados.
- Primeira fauna alienígena: Lumilu (floresta), Bolhote (praia) e Pedrino (montanha).

## Desenvolvimento
Os assets dos blocos e da fauna são gerados durante a validação/empacotamento:
- \`python3 tools/generate_inverted_pack.py\`
- \`python3 tools/generate_fauna.py\`

Validação: \`npm test\`, \`python3 -m unittest discover -s tests -p 'test_*.py' -v\` e \`npm run validate\`.

O pacote .mcaddon pode ser importado no Minecraft Bedrock. O CI valida arquivos e empacotamento; a validação visual e funcional final precisa ocorrer dentro do Minecraft Android.
