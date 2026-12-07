'use strict';
const GRID = 144; // Divisible by 8, 9 and 16, so every sample below is exact.
const SPEEDS = Object.freeze([1, -7]);
const modulo = (n, m) => ((n % m) + m) % m;

function frame(tick) {
  if (!Number.isInteger(tick) || tick < 0 || tick > GRID) throw new RangeError('Expected a tick from 0 to 144');
  const [slow, fast] = SPEEDS.map(speed => modulo(tick * speed, GRID));
  return {tick, slow, fast, gap: modulo(fast - slow, GRID), equal: slow === fast};
}

function sample(shots) {
  if (!Number.isInteger(shots) || shots < 1 || GRID % shots) throw new RangeError('Shot count must divide 144');
  return Array.from({length: shots}, (_, i) => frame(i * GRID / shots));
}

if (require.main === module) {
  for (const shots of [8,9,16]) {
    const rows = sample(shots);
    console.log(shots + ' shots: ' + rows.filter(x => x.equal).length + ' match, ' +
      rows.filter(x => !x.equal).length + ' differ');
  }
}
module.exports = {frame, sample, SPEEDS, GRID};
