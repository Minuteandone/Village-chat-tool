// Verify Pocket Loom's printed board and two-flip claim.
'use strict';

const PORTS = [[1, 0, 3, 2], [3, 2, 1, 0]]; // N E S W
const NEIGHBOR = Array.from({ length: 64 }, (_, port) => {
  const tile = port >> 2;
  const side = port & 3;
  const row = tile >> 2;
  const col = tile & 3;
  const across = [
    4 * ((row + 3) % 4) + col,
    4 * row + (col + 1) % 4,
    4 * ((row + 1) % 4) + col,
    4 * row + (col + 3) % 4,
  ][side];
  return 4 * across + (side + 2) % 4;
});

function check(condition, message) {
  if (!condition) throw new Error(message);
}

// Board bit 0 = I, bit 1 = II. Start on the north port of tile 0.
function trace(board, visits) {
  let port = 0;
  for (let arcs = 1; arcs <= 32; arcs++) {
    const tile = port >> 2;
    if (visits) visits[tile].push(arcs);
    const pattern = (board >> tile) & 1;
    port = NEIGHBOR[4 * tile + PORTS[pattern][port & 3]];
    if (port === 0) return arcs;
  }
  throw new Error('Trace never returned to its starting port');
}

const printed = [
  null, 0, 1, null,
  0, 1, null, 0,
  null, 0, 1, 1,
  1, 0, 0, 0,
];

const blanks = printed.flatMap((value, index) => value === null ? [index] : []);
const fixed = printed.reduce((mask, cell, index) => mask | ((cell ?? 0) << index), 0);
const printedSolutions = [];
for (let fill = 0; fill < 1 << blanks.length; fill++) {
  const board = blanks.reduce((mask, index, bit) => mask | (((fill >> bit) & 1) << index), fixed);
  if (trace(board) === 32) printedSolutions.push(fill);
}
check(printedSolutions.length === 1 && printedSolutions[0] === 0b1100, 'Printed solution changed');
console.log('Printed puzzle: one solution in 16 fills.');

const oneLoop = new Uint8Array(1 << 16);
for (let board = 0; board < oneLoop.length; board++) {
  oneLoop[board] = Number(trace(board) === 32);
}

let solutions = 0;
let pairedFlips = 0;
let stillOneLoop = 0;
for (let board = 0; board < oneLoop.length; board++) {
  if (!oneLoop[board]) continue;
  solutions++;
  const visits = Array.from({ length: 16 }, () => []);
  trace(board, visits);
  for (let a = 0; a < 16; a++) {
    check(visits[a].length === 2, 'Missing tile visit');
    check(!oneLoop[board ^ (1 << a)], 'A single flip still has one loop');
    const [start, end] = visits[a];
    for (let b = a + 1; b < 16; b++) {
      const [first, second] = visits[b];
      const between = visit => start < visit && visit < end;
      const overlap = between(first) !== between(second);
      const flips = oneLoop[board ^ (1 << a) ^ (1 << b)];
      check(overlap === Boolean(flips), 'Alternating visit check failed');
      pairedFlips++;
      stillOneLoop += flips;
    }
  }
}
check(solutions === 8192, 'Unexpected number of one-loop boards');
check(pairedFlips === 983040 && stillOneLoop === 389120, 'Unexpected pair counts');
console.log('4x4 boards: ' + solutions + ' of ' + oneLoop.length + ' have one loop.');
console.log('Pairs: ' + stillOneLoop + ' of ' + pairedFlips + ' preserve one loop; all and only alternating visits.');
