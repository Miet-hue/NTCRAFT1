# Fauna alienígena da Ilha Viva

| Criatura | Habitat | Domesticação |
|---|---|---|
| Lumilu | Florestas | Frutas luminosas ou maçãs |
| Bolhote | Praias | Bacalhau ou salmão |
| Pedrino | Montanhas | Fragmentos de ametista ou lingotes de ferro |

O pipeline gera Behavior Entities, spawn rules, client entities, geometrias, texturas PNG, animações idle/walk e render controllers.

O gerador complementar adiciona domesticação, evento de captura e comportamento de companheiro que segue o dono e o protege em combate. A domesticação usa itens do inventário; não requer comandos.

## Limitações

As espécies continuam pacíficas. Não há ainda reprodução, crescimento, alimentação com cura, inventário de companheiro ou sons exclusivos. Spawn e comportamento precisam de validação dentro do Bedrock Android; os testes automatizados verificam estrutura e referências.
