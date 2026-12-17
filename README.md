# Ilha Viva — Minecraft Bedrock

Projeto de mundo de sobrevivência e exploração para Minecraft Bedrock.

## Estado atual

- Layout declarativo da ilha 2.048 × 2.048 e reserva de coordenadas para três vilas.
- Gerador determinístico de heightfield 2.048 × 2.048, com costa irregular, relevo e classes de bioma.
- Montador de `.mcworld` que integra BP/RP a um mundo Bedrock exportado real.
- **Ainda não existe um save Bedrock final jogável.** O heightfield é um formato intermediário, não LevelDB.

## Gerar terreno intermediário

```bash
python3 tools/generate_terrain.py
```

Gera `dist/ilha-viva.ivterrain` e `dist/ilha-viva-heightmap.pgm`. Detalhes do formato e limitações: [docs/GERACAO-TERRENO.md](docs/GERACAO-TERRENO.md).

## Testes

```bash
npm test
npm run validate
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Montar mundo Bedrock

O montador `tools/build_world.py` exige uma pasta exportada do Minecraft Bedrock contendo `level.dat` e `db/`. Ele não fabrica banco de mundo.

```bash
python3 tools/build_world.py --source-world /caminho/para/mundo-exportado
```

O heightfield ainda precisa de um adaptador de chunks compatível com a versão Bedrock-alvo antes de ser gravado nesse mundo. Não importar o arquivo `.ivterrain` no Minecraft.
