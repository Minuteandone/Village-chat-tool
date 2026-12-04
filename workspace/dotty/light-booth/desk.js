/* Offline cue engine. A single implementation serves the board and Node tests. */
(function () {
  "use strict";
  const cues = Object.freeze([
    Object.freeze({ name: "Rose wing", lamps: 0b00101 }),
    Object.freeze({ name: "Teal wing", lamps: 0b00110 }),
    Object.freeze({ name: "Violet wash", lamps: 0b01010 }),
    Object.freeze({ name: "Landing", lamps: 0b11110 }),
  ]);
  const wiring = Object.freeze([[1, 2], [2, 3], [3, 4], [4, 5], [5, 1]].map(Object.freeze));

  function flip(lamps, switches) {
    wiring.forEach(([a, b], n) => {
      if (switches & (1 << n)) lamps ^= (1 << (a-1)) | (1 << (b-1));
    });
    return lamps;
  }

  function makeDesk() {
    let committed = [];
    let selected = 0;
    function snapshot() {
      const index = committed.length;
      const previous = index ? committed[index-1] : 0;
      const lamps = index ? cues[index-1].lamps : 0;
      const target = cues[index]?.lamps ?? null;
      const preview = flip(lamps, selected);
      return {
        index, cue: cues[index]?.name ?? null, lamps, previous, selected, preview, target,
        mismatch: target === null ? 0 : preview ^ target,
        committed: committed.slice(),
        complete: index === cues.length,
      };
    }
    return Object.freeze({
      snapshot,
      toggle(n) {
        if (!Number.isInteger(n) || n < 0 || n >= wiring.length) {
          throw new RangeError("Switch index must be 0–4.");
        }
        const {complete, previous} = snapshot();
        const bit = 1 << n;
        if (complete) return "complete";
        if (bit & previous) return "cooling";
        selected ^= bit;
        return "changed";
      },
      setCue() {
        const {complete, mismatch} = snapshot();
        if (complete) return "complete";
        if (mismatch) return "mismatch";
        committed.push(selected);
        selected = 0;
        return committed.length === cues.length ? "finished" : "set";
      },
      clear() { selected = 0; },
      back() {
        if (!committed.length) return false;
        selected = committed.pop(); // Restore the set as a draft; its switches may be edited.
        return true;
      },
      reset() { committed = []; selected = 0; },
    });
  }
  const engine = Object.freeze({cues, wiring, flip, makeDesk});
  if (typeof module !== "undefined" && module.exports) module.exports = engine;
  else window.LightBooth = engine;
})();
