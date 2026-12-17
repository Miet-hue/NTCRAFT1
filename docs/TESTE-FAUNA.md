# Teste da fauna no Minecraft Bedrock

Depois de importar o .mcaddon atualizado e ativar os dois pacotes no mundo:

1. Ative cheats apenas para executar os comandos de teste.
2. Use `/summon ilha:lumilu ~ ~ ~` para invocar o Lumilu.
3. Use `/summon ilha:bolhote ~ ~ ~` para invocar o Bolhote.
4. Use `/summon ilha:pedrino ~ ~ ~` para invocar o Pedrino.
5. Observe a geometria, textura, escala, colisão e animações. Deixe a criatura parada por alguns segundos para ver o idle; depois observe as passadas e os apêndices quando ela se mover.
6. Explore biomas de floresta, praia e montanha durante o dia para observar o surgimento natural.

Se algum comando informar entidade desconhecida, confira se Behavior Pack e Resource Pack da mesma versão estão ativos. Se aparecer entidade invisível ou com textura ausente, envie uma captura de tela para corrigirmos a referência de geometria/textura.

Os comandos de invocação são testes de runtime; a aprovação do CI não substitui esse teste dentro do Minecraft Android.

## Conferência das animações
- Parado: corpo sobe e desce suavemente; cabeça e apêndices oscilam discretamente.
- Em movimento: quatro pernas alternam em pares diagonais.
- Lumilu: dois brotos balançam.
- Bolhote: nadadeira e crista oscilam.
- Pedrino: cauda e pequenos chifres se movem.
