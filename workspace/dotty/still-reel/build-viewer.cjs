'use strict';
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {sample, frame, GRID} = require('./reel.cjs');
const load = name => readFileSync(join(__dirname, name),'utf8');
const table = Object.fromEntries([8,9].map(n => [n,{
  frames: sample(n), midpoints: Array.from({length:n}, (_,i)=>frame((i+0.5)*GRID/n))
}]));
function dial(id,color,marker) {
  return `<svg viewBox="0 0 100 100" aria-hidden="true" focusable="false">
  <circle cx="50" cy="50" r="46" fill="#102229" stroke="#537781"/>
  <path d="M50 8v6 M50 86v6 M8 50h6 M86 50h6" stroke="#bad0d0" fill="none"/>
  <g id="${id}-hand" stroke="${color}" fill="${color}"><path d="M50 50V16" stroke-width="3" stroke-linecap="round"/>${marker}</g>
  <circle cx="50" cy="50" r="3" fill="#f4f1dd"/>
</svg>`;
}
process.stdout.write(load('viewer.html.in')
  .replace('@@SLOW@@',dial('slow','#f4c77c','<circle cx="50" cy="16" r="4"/>'))
  .replace('@@FAST@@',dial('fast','#64cbbb','<rect x="46" y="12" width="8" height="8"/>'))
  .replace('@@DATA@@',`const GRID = ${GRID}, TABLE = ${JSON.stringify(table)};`)
  .replace('@@SCRIPT@@',load('viewer.js')));
