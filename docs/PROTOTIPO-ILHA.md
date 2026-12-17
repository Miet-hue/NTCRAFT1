# Protótipo 01 — Ilha 128×128

## Objetivo

Validar a lógica do perfil radial, transição oceano/praia/terra, elevação das colinas e zona montanhosa antes de produzir o mapa grande.

## Execução

Em mundo novo de teste, com cheats e Behavior Pack ativos:

```mcfunction
/scriptevent ilha:gerar
```

O gerador escreve uma área quadrada de 128×128 colunas, centrada no jogador, entre Y=55 e Y=90. A costa é arredondada; a variação de ruído evita um círculo matematicamente perfeito.

## Limitação conhecida

O protótipo gera blocos em lotes de 12 colunas por tick para reduzir picos de carga. O tempo total depende do dispositivo. Não execute duas gerações simultaneamente nem em mundo importante.
