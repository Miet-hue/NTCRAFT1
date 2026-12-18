import { startAutomaticInvertedWorldAccess } from "./dimensions/inverted-world.js";
import { startReflectionAudio } from "./boss/reflection-audio-controller.js";

// O terreno e as vilas já vêm materializados no .mcworld.
// O acesso à dimensão é automático pela entrada física da mina.
startAutomaticInvertedWorldAccess();
startReflectionAudio();
