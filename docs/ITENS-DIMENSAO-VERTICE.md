# Itens da Dimensão Vértice

Os materiais encontrados na Dimensão Vértice são itens reais de inventário, podem ser soltos no chão e são obtidos ao quebrar os blocos correspondentes:

| Bloco quebrado | Drop |
|---|---|
| Raízes de Cinza | Fibra de Raiz Sombria (1–2) |
| Fungo Violeta | Esporo Bioluminescente (1–2) |
| Musgo Bioluminescente | Esporo Bioluminescente (1–3) |
| Cristal Sombrio | Fragmento de Cristal Sombrio (1–2) |
| Cristal Luminoso | Fragmento de Cristal Luminoso (1–2) |
| Cristal de Portal | Cristal de Portal (1) |

## Receitas na bancada

- **Cristal de Portal:** 4 Fragmentos de Cristal Sombrio, 4 Fragmentos de Cristal Luminoso e 1 Fragmento de Ametista.
- **Lanterna Bioluminescente:** Esporos Bioluminescentes, Fibra de Raiz Sombria e graveto.

Os seis itens têm ícones 2D para inventário e modelos 3D próprios para serem segurados. As geometrias usam q.item_slot_to_bone_name(context.item_slot), vinculando o modelo ao slot de mão em primeira e terceira pessoa. O tamanho e a orientação iniciais são definidos por geometria, sem depender do componente legado minecraft:render_offsets.

A validação automática verifica JSON, texturas PNG, attachables, geometrias, vínculo de mão, receitas e loot tables. A validação visual final precisa ser feita dentro do Minecraft Bedrock, observando a mão em primeira e terceira pessoa.
