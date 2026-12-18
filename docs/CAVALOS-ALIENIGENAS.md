# Cavalos alienígenas montáveis

Três variantes originais aparecem no Overworld: Cavalo Verdejante, Cavalo Violeta e Cavalo Rosado. Cada uma tem modelo cúbico próprio, textura colorida, ovo de invocação, animações idle/walk/run e atributos distintos de vida, velocidade e salto.

A domesticação é feita com os alimentos definidos por espécie. Ao domesticar, o evento adiciona o grupo montável: sela não é necessária. O grupo ativa assento para um jogador, controle terrestre e comportamento de controle pelo passageiro.

A geração é determinística e ocorre no pipeline de empacotamento. Os testes automatizados verificam JSONs, referências, ossos, texturas, domesticação e componentes de montaria.

**Limitação da primeira entrega:** sons exclusivos e partículas luminosas ainda não estão incluídos; precisam de assets e validação específicos. A montagem e os controles devem ser confirmados dentro do Minecraft Bedrock Android.
