# Mundo-base oceânico — Ilha Viva

## Origem preservada

- Arquivo: `Water only world.mcworld`
- Mundo interno: `Water only world`
- Biblioteca ChatGPT: `/Ilha Viva/World Base/Water only world.mcworld`
- Tamanho: 126.885 bytes
- SHA-256: `eeb4650ade99b1e0021dd1492a49d2c23dfea83bdca8b423562474ce0ca64efb`

## Inspeção estrutural realizada

O arquivo foi aberto como ZIP e `testzip()` não encontrou entradas corrompidas. Foram encontrados:
- `level.dat` e `level.dat_old`
- `db/CURRENT`
- `db/MANIFEST-000015`
- `db/000014.ldb`
- `db/000017.log`
- metadados de packs e ícones do mundo

Isso confirma a presença dos arquivos estruturais esperados, mas ainda não é uma validação semântica completa do LevelDB nem prova de que o Minecraft Android conseguirá importar o mundo.

## Integração no projeto

Este mundo é a base oceânica escolhida para receber a ilha principal. A integração deve:
1. Trabalhar sempre sobre uma cópia do arquivo original.
2. Preservar o oceano fora da área de implantação.
3. Gravar a ilha de 2.048 × 2.048 blocos e depois posicionar as três vilas nas coordenadas definidas em `world/ilha-viva-world.json`.
4. Integrar os Behavior Packs e Resource Packs.
5. Empacotar o resultado como `.mcworld` e validar no Minecraft Bedrock Android.

## Limitação atual de versionamento

O binário original permanece preservado na Biblioteca do ChatGPT. Este commit versiona sua identificação, hash e inspeção, não o conteúdo binário. O arquivo ainda precisa ser incorporado ao repositório ou disponibilizado ao workflow de montagem antes de uma execução reproduzível no GitHub Actions.

## Estado

- [x] Arquivo original preservado.
- [x] Estrutura ZIP íntegra.
- [x] `level.dat` presente.
- [x] Diretório `db/` e arquivos LevelDB presentes.
- [ ] Validação semântica do LevelDB.
- [ ] Teste de importação no Minecraft Android.
- [ ] Binário disponível ao workflow GitHub.
- [ ] Ilha gravada em chunks Bedrock reais.
- [ ] `.mcworld` final gerado e testado.
