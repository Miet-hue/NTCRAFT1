# Origem do código importado

Snapshot importado em 2026-12-15, sem o histórico git original.

| Pasta | Projeto | Commit | Data do commit |
|---|---|---|---|
| `engine/` | https://github.com/luanti-org/luanti (versão 5.19.0) | `b9f2853b39cef24b8c10b419a831c2819728486d` | 2026-12-09 |
| `games/ntcraft/` | https://github.com/luanti-org/minetest_game | `9e895af6e9feb98332fa1a778001442f5669bc20` | 2026-10-30 |

Os arquivos foram copiados sem nenhuma modificação. Alterações do NTCRAFT1
entram em commits posteriores, para que `git diff` contra o upstream mostre
exatamente o que mudou.

## Atualizar a partir do upstream

Clone o upstream em outra pasta e gere o diff entre o commit registrado
acima e o commit novo:

```
git clone https://github.com/luanti-org/luanti /tmp/luanti-upstream
cd /tmp/luanti-upstream
git diff <commit-acima> <commit-novo> > /tmp/luanti.patch
cd <raiz do NTCRAFT1>
git apply --directory=engine --3way /tmp/luanti.patch
```

Como o histórico original não foi importado, não use `git merge` com o
upstream. Atualize a tabela acima a cada sincronização.
