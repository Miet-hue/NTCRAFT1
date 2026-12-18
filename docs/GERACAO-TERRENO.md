# Gerador de terreno da Ilha Viva

## Escopo desta etapa

`tools/generate_terrain.py` gera um heightfield determinístico de 2.048 × 2.048 colunas a partir de `world/ilha-viva-world.json`. O cálculo é independente do Minecraft e do Amulet: combina costa oval irregular, ruído em múltiplas escalas, elevação, classes de bioma e influência suave das três áreas reservadas às vilas.

O comando padrão cria:

- `dist/ilha-viva.ivterrain`: formato intermediário binário versionado por magic `IVTRN001`, com cabeçalho little-endian e uma amostra (altura int16, bioma uint8) por coluna.
- `dist/ilha-viva-heightmap.pgm`: prévia em escala de cinza de 512 × 512 pixels.

## Formato intermediário

Cabeçalho: `<8sHHhhB` (magic, largura, comprimento, origem X, origem Z, nível do mar). Depois do cabeçalho, as amostras seguem em ordem Z-major, cada uma como `<hB`.

IDs de bioma: 0 oceano, 1 praia, 2 planície, 3 floresta, 4 colinas, 5 montanha.

Este arquivo **não é um save Bedrock, não contém chunks LevelDB e não pode ser importado no Minecraft**. É um contrato de dados para um futuro adaptador de escrita de chunks, que deverá ser testado em uma cópia de um mundo real na versão-alvo antes de ser habilitado.

## Execução

```bash
python3 tools/generate_terrain.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Limitações conhecidas

- O gerador produz terreno/altura/bioma, não blocos detalhados, árvores, construções, cavernas, minério ou entidades.
- As vilas têm apenas influência de relevo; estruturas ainda não foram construídas.
- O heightfield não é prova de compatibilidade com Minecraft 27.0.
- A gravação em LevelDB/Bedrock permanece bloqueada até validar o adaptador com um mundo exportado e cópia de segurança.
