// Mapa determinístico dos 27 trechos da dublagem de O Reflexo.
 // Os tempos são relativos à gravação original (segundos).
 // Os arquivos OGG correspondentes serão colocados em RP/sounds/o_reflexo/.
export const REFLECTION_DIALOGUE = Object.freeze([
  { id: "fala_01", phase: "despertar", trigger: "spawn", text: "Então... você finalmente chegou.", start: 7.20, end: 10.39 },
  { id: "fala_02", phase: "despertar", trigger: "spawn_sequence", text: "Eu estava esperando por você.", start: 13.75, end: 16.46 },
  { id: "fala_03", phase: "despertar", trigger: "spawn_sequence", text: "Não deveria ter atravessado aquele portal...", start: 19.65, end: 23.41 },
  { id: "fala_04", phase: "despertar", trigger: "spawn_sequence", text: "Agora que chegou até aqui... não existe retorno.", start: 26.50, end: 30.50 },

  { id: "fala_05", phase: "cacada", trigger: "phase_2", text: "Você luta como alguém que conheço...", start: 33.93, end: 36.86 },
  { id: "fala_06", phase: "cacada", trigger: "phase_2_sequence", text: "Seus movimentos... seus medos... eu conheço todos.", start: 40.20, end: 44.14 },
  { id: "fala_07", phase: "cacada", trigger: "phase_2_sequence", text: "Pode correr... pode se esconder... isso não vai mudar seu destino!", start: 47.38, end: 51.83 },
  { id: "fala_08", phase: "cacada", trigger: "phase_2_sequence", text: "Eu sou muito mais poderoso do que você imagina!", start: 55.20, end: 59.14 },

  { id: "fala_09", phase: "ruptura", trigger: "phase_3", text: "Chega de brincadeiras!", start: 62.60, end: 64.86 },
  { id: "fala_10", phase: "ruptura", trigger: "phase_3_sequence", text: "Você está começando a me irritar!", start: 67.98, end: 70.74 },
  { id: "fala_11", phase: "ruptura", trigger: "phase_3_sequence", text: "Olhe ao seu redor... este mundo pertence a mim!", start: 73.83, end: 77.88 },
  { id: "fala_12", phase: "ruptura", trigger: "phase_3_sequence", text: "Agora você vai conhecer a verdadeira escuridão!", start: 81.15, end: 85.08 },

  { id: "fala_13", phase: "furia_final", trigger: "final_phase", text: "Não... isso não deveria acontecer!", start: 88.40, end: 91.29 },
  { id: "fala_14", phase: "furia_final", trigger: "final_phase_sequence", text: "Como você conseguiu destruir meu poder?!", start: 94.37, end: 97.51 },
  { id: "fala_15", phase: "furia_final", trigger: "final_phase_sequence", text: "EU NÃO VOU SER DERROTADO!", start: 100.76, end: 103.19 },
  { id: "fala_16", phase: "furia_final", trigger: "final_phase_sequence", text: "SE EU CAIR... VOCÊ CAIRÁ COMIGO!", start: 106.30, end: 108.78 },

  { id: "fala_17", phase: "combate", trigger: "taunt", text: "Você não consegue me alcançar!", start: 112.33, end: 115.05 },
  { id: "fala_18", phase: "combate", trigger: "melee_hit", text: "Sinta sua própria força!", start: 118.29, end: 120.97 },
  { id: "fala_19", phase: "combate", trigger: "pursuit", text: "Não fuja de mim!", start: 124.01, end: 125.83 },
  { id: "fala_20", phase: "combate", trigger: "pursuit", text: "Venha enfrentar seu destino!", start: 128.98, end: 131.40 },
  { id: "fala_21", phase: "combate", trigger: "teleport", text: "DESAPAREÇA!", start: 134.75, end: 136.18 },
  { id: "fala_22", phase: "combate", trigger: "dragon_breath", text: "QUEIME NA ESCURIDÃO!", start: 139.53, end: 141.40 },

  { id: "fala_23", phase: "derrota", trigger: "death", text: "Não... isso não pode estar acontecendo...", start: 145.03, end: 148.42 },
  { id: "fala_24", phase: "derrota", trigger: "death_sequence", text: "Meu poder... está desaparecendo...", start: 152.02, end: 154.82 },
  { id: "fala_25", phase: "derrota", trigger: "death_sequence", text: "Como... você conseguiu...?", start: 158.53, end: 160.88 },
  { id: "fala_26", phase: "derrota", trigger: "death_sequence", text: "Talvez... você seja diferente...", start: 164.22, end: 167.11 },
  { id: "fala_27", phase: "derrota", trigger: "death_sequence", text: "Mas... eu ainda... existo...", start: 170.68, end: 173.07 }
].map((line) => Object.freeze({
  ...line,
  soundId: "ilha.o_reflexo." + line.id,
  file: "sounds/o_reflexo/" + line.id
})));
