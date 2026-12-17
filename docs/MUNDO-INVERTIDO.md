# Mundo Invertido — primeira implementação

## O que foi adicionado

- Dimensão Bedrock ilha:mundo_invertido definida em BP/dimensions/mundo_invertido.json.
- Gerador void, altura de -64 a 319 e bioma base Deep Dark.
- Evento /scriptevent ilha:invertido para entrar e /scriptevent ilha:retornar para voltar.
- Plataforma de chegada com piso de deepslate, borda de blackstone e focos de ametista/luz.
- A posição original é mantida em memória durante a sessão; sem posição guardada, o retorno usa a coordenada reservada para a entrada nas minas da Vila Montanhosa.

## Limitações desta etapa

- O ambiente ainda é uma dimensão vazia com uma plataforma segura; cavernas, lagos, cristais, vegetação, minérios e o chefe O Reflexo ainda não foram construídos.
- A posição de retorno de contingência depende de a ilha final já existir nessa região.
- Os testes automatizados validam JSON e fluxo estático, não substituem teste dentro do Minecraft Android.
- A chegada usa tentativas limitadas para aguardar o carregamento do chunk; o comportamento precisa ser confirmado no cliente da versão-alvo.

## Teste no Minecraft

Com o Behavior Pack ativo e cheats habilitados:

1. Execute /scriptevent ilha:invertido.
2. Confirme que aparece a plataforma no Mundo Invertido e que o jogador não cai no vazio.
3. Execute /scriptevent ilha:retornar.
4. Confirme o retorno à posição de origem.

O evento de teste não representa ainda um portal físico nas minas. Esse portal será integrado quando a estrutura da Vila Montanhosa for construída.
