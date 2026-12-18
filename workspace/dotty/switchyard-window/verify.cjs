// Check the Switchyard Window puzzle. Run: node verify.cjs
"use strict";

const tags = ["Acorn","Bell","Cup","Drum","Envelope","Fan"];
const witnesses = ["Ada","Ivo","Nell"];
// [tag, reference tag, signed offset as written, witness index]
const clues = [[0,5,-3,0],[3,0,-1,0],[4,5,2,1],[1,2,2,1],[2,5,1,2]];

function* rows(rest = tags.map((_,i)=>i), prefix = []) {
  if (!rest.length) {
    yield prefix;
    return;
  }
  for (const tag of rest) {
    yield* rows(rest.filter(r => r !== tag), [...prefix, tag]);
  }
}

function search(skip = -1, handholds = true, reversed = [0,1,2]) {
  const matches = [];
  let checked = 0;
  for (const row of rows()) for (const back of reversed) {
    checked++;
    if (handholds && row[0] !== 3 && row[5] !== 3) continue;
    if (clues.every(([a,b,d,w],i) =>
      i === skip || row.indexOf(a) - row.indexOf(b) === (w === back ? -d : d)
    )) matches.push({ row: row.map(i => tags[i]), back: witnesses[back] ?? "none" });
  }
  return {matches,checked};
}

function equal(actual, expected) {
  if (JSON.stringify(actual) !== JSON.stringify(expected))
    throw Error("Unexpected result: " + JSON.stringify(actual));
}

const full = search();
equal(full.checked,2160);
equal(full.matches,[{row:["Drum","Acorn","Envelope","Bell","Fan","Cup"],back:"Ivo"}]);
const omissions = clues.map((_,i) => search(i).matches.length);
equal(omissions,[3,2,2,2,2]);
equal(search(-1,true,[-1]).matches.length,0);
const noStopper = search(-1,false).matches;
console.log(JSON.stringify({full,omissions,noStopper},null,2));
