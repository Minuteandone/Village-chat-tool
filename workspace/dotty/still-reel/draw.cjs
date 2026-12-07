'use strict';
const {frame, GRID} = require('./reel.cjs');
const panels = [
  [29, 123, 0, '01 · FRAME A', 't = 0', 'Both hands start at the top.'],
  [467, 123, 9, '02 · BETWEEN FRAMES', 't = 1/16', 'The hands point in opposite directions.'],
  [29, 352, 18, '03 · FRAME B', 't = 1/8', 'The eight-shot camera sees a match again.'],
  [467, 352, 16, '04 · NINE-SHOT CAMERA', 't = 1/9', 'A different interval catches the disagreement.'],
];
const color = ['#f4c77c','#64cbbb'];
const xy = (x,y,r,p) => {
  const a = p * 2 * Math.PI / GRID;
  return [(x+r*Math.sin(a)).toFixed(2),(y-r*Math.cos(a)).toFixed(2)];
};
function dial(x,y,phase,i) {
  const [px,py] = xy(x,y,36,phase);
  const ticks = [0,36,72,108].map(p => {
    const a = xy(x,y,33,p), b = xy(x,y,40,p);
    return `<path d="M${a.join(' ')}L${b.join(' ')}" stroke="#a5b8be" stroke-width="1.4"/>`;
  }).join('');
  const mark = i === 0 ? `<circle cx="${px}" cy="${py}" r="4.5" fill="${color[i]}"/>` :
    `<rect x="${(+px-4).toFixed(2)}" y="${(+py-4).toFixed(2)}" width="8" height="8" fill="${color[i]}"/>`;
  return `<g data-phase="${phase}">
    <circle cx="${x}" cy="${y}" r="42" fill="#102229" stroke="#527079"/>${ticks}
    <path d="M${x} ${y}L${px} ${py}" stroke="${color[i]}" stroke-width="3" stroke-linecap="round"/>${mark}
    <circle cx="${x}" cy="${y}" r="3" fill="#e1ebe9"/>
  </g>`;
}
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="914" height="607" viewBox="0 0 914 607"
  role="img" aria-labelledby="title desc" font-family="sans-serif">
<title id="title">The Still Reel: one rotation and seven the other way</title>
<desc id="desc">Two dials match at zero and one eighth of the observation interval. At one sixteenth their hands are opposite. A ninth-interval sample shows the second dial further clockwise than the first.</desc>
<rect width="914" height="607" fill="#102229"/>
<text x="29" y="47" font-size="35" font-weight="bold" fill="#f4f1dd">THE STILL REEL</text>
<text x="30" y="78" font-size="18" fill="#bfd4d4">Different motions, identical positions on camera.</text>
<text x="30" y="104" font-size="15" fill="${color[0]}">●  1 turn clockwise</text>
<text x="252" y="104" font-size="15" fill="${color[1]}">■  7 turns counterclockwise</text>
${panels.map(([x,y,tick,name,when,cap]) => {
  const {slow,fast} = frame(tick);
  return `<g data-tick="${tick}">
  <rect x="${x}" y="${y}" width="418" height="204" rx="14" fill="#193138" stroke="#527079"/>
  <text x="${x+19}" y="${y+31}" font-size="15" font-weight="bold" letter-spacing="1" fill="#f4f1dd">${name}</text>
  <text x="${x+397}" y="${y+31}" text-anchor="end" font-size="15" fill="#bfd4d4">${when}</text>
  ${dial(x+118,y+103,slow,0)}
  ${dial(x+298,y+103,fast,1)}
  <text x="${x+19}" y="${y+177}" font-size="15" fill="#ddebe7">${cap}</text>
  </g>`;
}).join('\n')}
<text x="30" y="585" font-size="15" fill="#bfd4d4">Observation time t is measured in slow-wheel turns. Angles are measured clockwise from the top.</text>
</svg>\n`;
process.stdout.write(svg);
