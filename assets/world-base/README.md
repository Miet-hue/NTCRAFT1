# Mundo-base oceânico da Ilha Viva

## Arquivo de referência

- Nome recebido: `Water only world.mcworld`
- Nome interno: `Water only world`
- Origem: mundo oceânico Bedrock fornecido pelo usuário (download de Water Only World).
- Arquivo preservado na Biblioteca do ChatGPT: `/Ilha Viva/World Base/Water only world.mcworld`
- SHA-256: `eeb4650ade99b1e0021dd1492a49d2c23dfea83bdca8b423562474ce0ca64efb`
- Tamanho: 126.885 bytes.

## Inspeção do arquivo recebido

O arquivo foi aberto como ZIP e passou em `ZipFile.testzip()` sem erros.

Entradas essenciais confirmadas:
- `level.dat`
- `level.dat_old`
- `db/CURRENT`
- `db/MANIFEST-000015`
- `db/000014.ldb`
- `db/000017.log`

Também contém `world_resource_packs.json`, `world_behavior_packs.json`, `levelname.txt` e ícones do mundo.

## Estado e limites

- **Estrutura de arquivo:** verificada.
- **Banco LevelDB:** arquivos estruturais presentes; ainda não foi aberto por um leitor LevelDB para validar semanticamente todos os registros.
- **Compatibilidade no Minecraft Android:** pendente de importação e teste no dispositivo.
- **Uso:** candidato a mundo-base para o montador `.mcworld` da Ilha Viva.
- **Não é o mapa final:** não contém ainda a ilha de 2.048 × 2.048, as três vilas ou o Mundo Invertido.

## Regra de preservação

Manter o arquivo original sem alterações. Qualquer integração deve ocorrer em uma cópia e preservar o SHA-256 acima como referência de origem.

## Localização do binário

O binário original está preservado na Biblioteca do ChatGPT, no caminho indicado acima. Este documento registra sua identidade e validação; não substitui o arquivo `.mcworld` nem afirma que o binário já esteja versionado neste repositório.
