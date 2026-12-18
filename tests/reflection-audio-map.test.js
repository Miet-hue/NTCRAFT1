import test from "node:test";
import assert from "node:assert/strict";
import { REFLECTION_DIALOGUE } from "../BP/scripts/boss/reflection-audio-map.js";

test("O Reflexo possui os 27 trechos da dublagem em ordem", () => {
  assert.equal(REFLECTION_DIALOGUE.length, 27);
  assert.deepEqual(
    REFLECTION_DIALOGUE.map((line) => line.id),
    Array.from({ length: 27 }, (_, index) => `fala_${String(index + 1).padStart(2, "0")}`)
  );
});

test("cada fala tem fase, gatilho, texto, intervalo e destino de áudio", () => {
  for (const line of REFLECTION_DIALOGUE) {
    assert.ok(line.phase);
    assert.ok(line.trigger);
    assert.ok(line.text);
    assert.ok(line.end > line.start, line.id);
    assert.ok(line.soundId.startsWith("ilha.o_reflexo."));
    assert.ok(line.file.startsWith("sounds/o_reflexo/"));
  }
});

test("as falas de teleporte e bafo estão reservadas para os ataques correspondentes", () => {
  assert.equal(REFLECTION_DIALOGUE.find((line) => line.id === "fala_21").trigger, "teleport");
  assert.equal(REFLECTION_DIALOGUE.find((line) => line.id === "fala_22").trigger, "dragon_breath");
});
