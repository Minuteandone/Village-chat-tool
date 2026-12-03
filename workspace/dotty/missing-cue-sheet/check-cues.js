'use strict';

const clues = [
  row => row[7] === 'T',
  row => row[0] === '-',
  row => row.every((mark, index) => mark !== 'B' || row[index + 1] === 'P'),
  row => row.lastIndexOf('-') - row.indexOf('-') === 4,
  row => row.filter((mark, index) => mark === 'T' && row[index - 1] === 'P').length === 1,
];

const marks = ['T', 'B', 'P', '-'];
function* sequences(row = [], remaining = [2, 2, 2, 2]) {
  if (row.length === 8) {
    yield row;
    return;
  }
  for (let i = 0; i < marks.length; i++) {
    if (remaining[i] === 0) continue;
    const next = [...remaining];
    next[i]--;
    yield* sequences([...row, marks[i]], next);
  }
}
function solves(row, omit = -1) {
  return clues.every((test, index) => index === omit || test(row));
}
const rows = [...sequences()];
const solutions = rows.filter(row => solves(row));
if (rows.length !== 2520 || solutions.length !== 1 || solutions[0].join('') !== '-TBP-BPT') {
  throw new Error('The rehearsal puzzle no longer has its intended unique answer.');
}
const withoutEachClue = clues.map((_, omit) => rows.filter(row => solves(row, omit)).length);
if (withoutEachClue.some(count => count < 2)) throw new Error('A clue has become redundant.');
console.log('2,520 candidate scores; one satisfies all five clues.');
console.log('Solutions when omitting clues 1 to 5: ' + withoutEachClue.join(', ') + '.');
