"use strict";
const assert = require("node:assert/strict");
const { BOARD, initial, move, winner, solve } = require("./weather.js");
const start = initial(BOARD);
assert.deepEqual(start, {pos: 20, phase: 0, note: false});
assert.equal(move(BOARD, start, "W").error, "You can only wait under a roof.");
assert.equal(move(BOARD, start, "U").required, 2);
assert.equal(move(BOARD, start, "D").error, "There is no path in that direction.");
assert.deepEqual(start, initial(BOARD)); // Probes never advance time.
assert.equal(winner(BOARD, {pos: 24, phase: 0, note: false}), false);
const best = solve(BOARD);
assert.deepEqual(best, {distance: 15, ways: 1, path: "RURWUUULRDDDDRR"});
assert.equal(solve(BOARD, false).distance, 18);
let replay = start;
for (const [i, cmd] of [...best.path].entries()) {
  const next = move(BOARD, replay, cmd);
  assert.ok(!next.error, next.error);
  assert.equal(next.phase, (replay.phase + 1) % 3);
  assert.equal(next.note, i >= 7);
  if (cmd === "W") assert.equal(next.pos, replay.pos);
  replay = next;
}
assert.ok(winner(BOARD, replay));
console.log("Rain Post: unique 15-turn route; shortest without roofs is 18.");
