# Arquitetura de entrega do mundo Ilha Viva

## Decisão

A entrega principal é um mundo Minecraft Bedrock (.mcworld) com Behavior Pack e Resource Pack ativados. O .mcaddon permanece como distribuição complementar.

## Geração real do terreno

O mapa de 2.048 × 2.048 blocos é definido por `world/ilha-viva-world.json` e calculado por `tools/generate_terrain.py`, que produz um heightfield intermediário IVTRN001. Esse arquivo, sozinho, não é um mundo Minecraft.

`tools/build_world.py` recebe um mundo Bedrock real (.mcworld ou diretório exportado), abre o LevelDB usando Amulet Core e grava blocos em chunks reais. A geração é limitada às colunas de terra e às faixas costeiras dentro do contrato 2.048 × 2.048; o oceano externo do mundo-base é preservado. Depois, BP/RP são copiados para o save e os manifestos de ativação são escritos.

## Dependências e compatibilidade

- Amulet Core é a biblioteca de leitura/escrita de saves usada pelo montador.
- O workflow usa uma base Bedrock estável 26.50 publicada sob licença MIT, baixada apenas durante a execução; os créditos estão em `assets/world-base/THIRD-PARTY-NOTICES.md`.
- O mundo oceânico originalmente enviado pelo usuário continua preservado na Biblioteca, mas não é redistribuído no repositório.
- Não usar mundos Beta/Preview como entrada do Amulet; validar sempre o resultado no Minecraft Android.

## Pipeline

1. Baixar e validar o .mcworld-base (level.dat, db/CURRENT e ZIP).
2. Gerar o heightfield determinístico de 2.048 × 2.048.
3. Abrir o save com Amulet Core e gravar o relevo como blocos Bedrock em chunks.
4. Integrar BP e RP e gravar `world_behavior_packs.json` e `world_resource_packs.json`.
5. Gerar `dist/IlhaViva.mcworld` e verificar os arquivos obrigatórios e a integridade ZIP.
6. Publicar o .mcworld e o .mcaddon como artifacts separados.

A criação do ZIP e a leitura/escrita do LevelDB pelo Amulet não substituem o teste visual e funcional no Minecraft Android. O pipeline não declara jogabilidade confirmada sem esse teste.

## Limites desta etapa

- O terreno é materializado em chunks; o detalhamento de árvores, recursos, cavernas e construções das três vilas continua em etapas de conteúdo próprias.
- As coordenadas das vilas em `world/ilha-viva-world.json` são reservas de implantação. A geração de suas estruturas ainda precisa ser materializada e validada.
- A Dimensão Vértice, sua fauna e seus sistemas de gameplay dependem de validação no cliente Bedrock da versão estável usada no Android.

## Uso local

```bash
python -m pip install -r requirements-world.txt
python tools/generate_terrain.py --output dist/ilha-viva.ivterrain
python tools/build_world.py --source-world /caminho/para/mundo.mcworld --terrain-file dist/ilha-viva.ivterrain --output dist/IlhaViva.mcworld
```
