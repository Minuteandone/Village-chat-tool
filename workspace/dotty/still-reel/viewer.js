'use strict';
const $ = id => document.getElementById(id);
let cadence = 8, shot = 0, half = false;
const angle = phase => phase * 360 / GRID;

function populateStrip() {
  const strip = $('reel');
  strip.textContent = '';
  strip.style.setProperty('--shots', cadence);
  for (const [i, f] of TABLE[cadence].frames.entries()) {
    const li = document.createElement('li');
    li.textContent = f.equal ? '✓' : '×';
    li.setAttribute('aria-label', `Shot ${i + 1}: ${f.equal ? 'same position' : 'different positions'}`);
    strip.appendChild(li);
  }
}
function render() {
  const rows = TABLE[cadence];
  const f = (half ? rows.midpoints : rows.frames)[shot];
  for (const [id, p] of [['slow', f.slow], ['fast', f.fast]]) {
    $(id + '-hand').setAttribute('transform', `rotate(${angle(p)} 50 50)`);
    $(id + '-angle').textContent = angle(p) + '°';
  }
  const t = half ? `${2*shot+1}/${2*cadence}` : (shot === 0 ? '0' : `${shot}/${cadence}`);
  $('where').textContent = (half ? `Halfway after shot ${shot + 1}` : `Shot ${shot + 1} of ${cadence}`) + ` · t = ${t}`;
  $('relationship').textContent = f.equal ? 'The hands point the same way.' :
    (f.gap === GRID / 2 ? 'The hands point in opposite directions.' : 'The hands point different ways.');
  $('peek').setAttribute('aria-pressed', String(half));
  $('range').max = cadence - 1;
  $('range').value = shot;
  $('range').setAttribute('aria-valuetext', `Shot ${shot + 1} of ${cadence}`);
  $('back').disabled = shot === 0;
  $('next').disabled = shot === cadence - 1;
  Array.from($('reel').children).forEach((item,i) => item.setAttribute('aria-current', String(i === shot)));
  const matches = rows.frames.filter(f => f.equal).length;
  $('count').textContent = `${matches} of ${cadence} camera shots show the same position.`;
}
function move(target) {
  shot = Math.max(0, Math.min(cadence - 1, target));
  render();
}
for (const n of [8, 9]) $('cam' + n).addEventListener('change', event => {
  if (!event.target.checked) return;
  cadence = n;
  populateStrip();
  move(shot);
});
$('back').addEventListener('click', () => move(shot - 1));
$('next').addEventListener('click', () => move(shot + 1));
$('range').addEventListener('input', event => move(Number(event.target.value)));
$('peek').addEventListener('click', () => { half = !half; render(); });
populateStrip();
render();
