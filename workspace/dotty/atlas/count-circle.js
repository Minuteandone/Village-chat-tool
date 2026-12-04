'use strict';

// Independent graph-paper count for radii n and n + 1/2.
function count(twiceRadius) {
  const squaredDiameter = twiceRadius ** 2;
  const reach = Math.floor(twiceRadius / 2);
  let closed = 1 + 4 * reach;
  let rim = twiceRadius % 2 === 0 ? 4 : 0;
  for (let x = 1; x <= reach; x++) {
    const room = squaredDiameter - 4 * x * x;
    let y = Math.floor(Math.sqrt(room) / 2);
    // The comparisons decide inclusion in integer arithmetic.
    while (4 * (y + 1) ** 2 <= room) y++;
    while (4 * y * y > room) y--;
    closed += 4 * y;
    if (y > 0 && 4 * y * y === room) rim += 4;
  }
  return { closed, rim };
}

function brute(twiceRadius) {
  const reach = Math.floor(twiceRadius / 2);
  let closed = 0, rim = 0;
  for (let x = -reach; x <= reach; x++) {
    for (let y = -reach; y <= reach; y++) {
      const squared = 4 * (x * x + y * y);
      if (squared <= twiceRadius ** 2) closed++;
      if (squared === twiceRadius ** 2) rim++;
    }
  }
  return { closed, rim };
}

function experiment(limit, offset) {
  let whole = 0, half = 0, none = 0, deficits = 0;
  for (let n = 1; n <= limit; n++) {
    const { closed, rim } = count(2 * n + offset);
    const r = n + offset / 2;
    const err = closed - Math.PI * r * r;
    const normalize = Math.sqrt(r);
    whole += err / normalize;
    half += (err - rim / 2) / normalize;
    none += (err - rim) / normalize;
    deficits += Number(err < 0);
  }
  return { whole: whole / limit, half: half / limit, none: none / limit, deficits };
}

for (let k = 2; k <= 41; k++) {
  const a = count(k), b = brute(k);
  if (a.closed !== b.closed || a.rim !== b.rim) throw new Error('Brute count disagrees at ' + k / 2);
}
for (const start of [100, 1000, 6000]) {
  for (const offset of [0, 1]) {
    const result = experiment(start, offset);
    const summary = [result.whole,result.half,result.none].map(x => x.toFixed(6)).join('  ');
    console.log(start + '  +' + (offset / 2) + '  ' + summary + '  ' + result.deficits);
  }
}
