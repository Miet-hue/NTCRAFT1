# Animações

O jogador (`minecraft:player`) usa as animações e o modelo vanilla do jogo. Um override anterior
(cópia manual do cliente do jogador mais um controlador próprio de movimento) rodava por cima de
`move.arms`/`move.legs` no mesmo osso e deixava as animações dos personagens quebradas; foi removido.

Animações próprias existem apenas para as criaturas alienígenas (`*.animation.json`).
`tests/test_player_animations.py` impede que o override volte.
