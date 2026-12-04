'use strict';

// Tick's calibration hop. Coordinates use a shared 220 × 175 frame.
const FLOOR = 130;
const PIN = { x: 108, y: FLOOR - 4 };
const poses = [
  { t: 0,   name: 'Ready',   note: 'Foot planted',      x: 108, y: 92,  sx: 1,    sy: 1,    tilt: 0,   hand: -75, blink: false },
  { t: 180, name: 'Wind up', note: 'Body leans back',   x: 98,  y: 101, sx: 1.16, sy: .76,  tilt: -14, hand: -57, blink: false },
  { t: 245, name: 'Push',    note: 'Last floor contact', x: 114,y: 84,  sx: .91,  sy: 1.13, tilt: 12,  hand: -12, blink: false },
  { t: 420, name: 'Float',   note: 'Foot clears floor', x: 118, y: 54,  sx: .98,  sy: 1.02, tilt: 9,   hand: 24,  blink: false, foot: { x: 113, y: 86 } },
  { t: 590, name: 'Land',    note: 'Same contact point', x: 117,y: 103, sx: 1.17, sy: .72,  tilt: 8,   hand: 48,  blink: true },
  { t: 800, name: 'Settle',  note: 'Back to the start', x: 108, y: 92,  sx: 1,    sy: 1,    tilt: 0,   hand: -75, blink: false },
];

function ankle(p) {
  const a = p.tilt * Math.PI / 180, hook = 21 * p.sy;
  return { x: p.x - Math.sin(a) * hook, y: p.y + Math.cos(a) * hook };
}

function tick(p) {
  const shoulder = ankle(p);
  const foot = p.foot || PIN;
  const leg = 'M' + shoulder.x.toFixed(2) + ' ' + shoulder.y.toFixed(2) +
    ' Q' + ((foot.x + shoulder.x) / 2).toFixed(2) + ' ' + (foot.y - 8).toFixed(2) +
    ' ' + foot.x + ' ' + foot.y;
  return [
    '<ellipse cx="' + PIN.x + '" cy="' + (FLOOR + 4) + '" rx="' + (p.foot ? 13 : 18) +
      '" ry="4" fill="#241727" opacity="' + (p.foot ? .24 : .55) + '"/>',
    '<path d="' + leg + '" stroke="#f7cb81" stroke-width="5" stroke-linecap="round" fill="none"/>',
    '<path d="M-3 -7h8l2 4h5q3 0 3 3v4H-6v-5z" transform="translate(' +
      foot.x + ' ' + foot.y + ')" fill="#f4bd75" stroke="#291b2b" stroke-width="1.4"/>',
    '<g transform="translate(' + p.x + ' ' + p.y + ') rotate(' + p.tilt + ') scale(' + p.sx + ' ' + p.sy + ')">',
    '<path d="M-6-25v-7h12v7" fill="#f7cb81" stroke="#291b2b" stroke-width="2"/>',
    '<ellipse rx="30" ry="23" fill="#e88670" stroke="#291b2b" stroke-width="2.6"/>',
    '<ellipse rx="22" ry="17" fill="#fff0c9" stroke="#a65353" stroke-width="2"/>',
    '<path d="M0-12v2m0 20v2m-17-12h2m30 0h2" stroke="#ad765f" stroke-width="1.2" stroke-linecap="round"/>',
    '<path d="M0 0h13" transform="rotate(' + p.hand + ')" stroke="#984957" stroke-width="2.4" stroke-linecap="round"/>',
    '<circle r="1.9" fill="#291b2b"/>',
    (p.blink ? '<path d="M-10 6h3m13 0h3" stroke="#291b2b" stroke-width="1.4" stroke-linecap="round"/>' :
      '<path d="M-9 7v-1m17 1v-1" stroke="#291b2b" stroke-width="2.5" stroke-linecap="round"/>'),
    '</g>',
  ].join('');
}

function frame(p, i) {
  return [
    '<g transform="translate(' + (21 + 229 * (i % 3)) + ' ' + (104 + 182 * Math.floor(i / 3)) + ')">',
    '<rect width="220" height="173" rx="9" fill="#53394f"/>',
    '<rect y="130" width="220" height="43" rx="3" fill="#3c2a3f"/>',
    '<path d="M0 130H220" stroke="#c8976d" stroke-width="1"/>',
    '<path d="M108 131v12m-5-3h10" fill="none" stroke="#f2b972" stroke-width="1.4" opacity=".7"/>',
    '<text x="11" y="22" class="time">' + String(p.t).padStart(3, '0') + ' ms</text>',
    tick(p),
    '<text x="11" y="160" class="name">' + p.name + '</text>',
    '<text x="210" y="160" text-anchor="end" class="note">' + p.note + '</text>',
    '</g>',
  ].join('');
}

function sheet() {
  return [
    '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="510" viewBox="0 0 720 510" role="img" aria-labelledby="title desc">',
    '<title id="title">Tick’s calibration hop</title>',
    '<desc id="desc">Six key poses. Tick plants one foot, leans back, pushes off, floats, lands at the same spot, and settles. A small floor mark shows the contact point.</desc>',
    '<style>text{font-family:DejaVu Sans,sans-serif}.title{font-family:DejaVu Serif,serif;font-size:34px;fill:#ffedc7;font-weight:bold}.tag{font-size:12px;fill:#f2b972;font-weight:bold;letter-spacing:2px}.time,.note{font-size:11px;fill:#edc9a2}.name{font-size:13px;font-weight:bold;fill:#ffedc7}</style>',
    '<rect width="720" height="510" rx="13" fill="#291b2b"/>',
    '<text x="21" y="35" class="tag">POCKET STAGE  /  MOTION STUDY 01</text>',
    '<text x="21" y="76" class="title">Tick’s calibration hop</text>',
    ...poses.map(frame),
    '<text x="21" y="488" class="note">The floor pin stays put. Tick’s body squashes, stretches, and leans around it.</text>',
    '</svg>\n',
  ].join('\n');
}

module.exports = { FLOOR, PIN, poses, ankle, tick, sheet };
if (require.main === module) process.stdout.write(sheet());
