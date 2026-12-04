'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { poses, PIN, FLOOR, tick } = require('./tick');
const FPS = 25;
const LOOP_MS = 1080;
const { t: lift } = poses[2];
const { t: apex, foot: top } = poses[3];
const { t: land } = poses[4];
const mix = (a, b, u) => a + (b-a) * u;

function poseAt(ms) {
  const t = Math.max(0, Math.min(poses.at(-1).t, ms));
  const i = poses.findIndex((p, j) => j > 0 && p.t >= t);
  const a = poses[i-1], b = poses[i];
  const u = (t-a.t) / (b.t-a.t);
  const eased = u*u*(3-2*u);
  const shape = {};
  for (const key of ['x','sx','sy','tilt','hand']) shape[key] = mix(a[key], b[key], eased);
  if (t > lift && t < land) {
    // Approach the apex slowly and return to floor height at impact.
    const rise = t <= apex ? (t-lift)/(apex-lift) : (land-t)/(land-apex);
    const arc = rise * (2-rise);
    shape.foot = { x: mix(PIN.x, top.x, arc), y: mix(PIN.y, top.y, arc) };
    shape.y = mix(t <= apex ? poses[2].y : poses[4].y, poses[3].y, arc);
  } else {
    shape.y = mix(a.y, b.y, eased);
  }
  shape.blink = t >= 565 && t <= 630;
  return shape;
}

function frame(t) {
  const p = poseAt(t);
  return [
    '<svg xmlns="http://www.w3.org/2000/svg" width="440" height="344" viewBox="0 0 220 172">',
    '<rect width="220" height="172" fill="#291b2b"/>',
    '<ellipse cx="108" cy="86" rx="85" ry="63" fill="#53394f"/>',
    '<path d="M0 130H220V172H0z" fill="#3c2a3f"/>',
    '<path d="M0 130H220" stroke="#c8976d" stroke-width="1"/>',
    '<path d="M108 131v12m-5-3h10" fill="none" stroke="#f2b972" stroke-width="1.4" opacity=".7"/>',
    '<text x="11" y="17" font-family="DejaVu Sans,sans-serif" font-size="9" font-weight="bold" fill="#f2b972">POCKET STAGE  /  MOTION STUDY 01</text>',
    tick(p),
    '<text x="11" y="158" font-family="DejaVu Serif,serif" font-size="13" font-weight="bold" fill="#ffedc7">Tick’s calibration hop</text>',
    '</svg>',
  ].join('\n');
}

function verify() {
  let air = 0, contact = 0;
  for (let t=0; t<=LOOP_MS; t++) {
    const p = poseAt(t);
    if (p.foot) {
      air++;
      assert.ok(p.foot.y + 4 < FLOOR);
    } else {
      contact++;
      assert.ok(tick(p).includes('translate(' + PIN.x + ' ' + PIN.y + ')'));
    }
  }
  assert.equal(air, land-lift-1);
  assert.equal(contact, LOOP_MS+1-air);
  assert.deepEqual(poseAt(apex).foot, top);
  assert.equal(frame(0), frame(LOOP_MS));
}

if (require.main === module) {
  verify();
  const out = process.argv[2];
  if (out) {
    fs.mkdirSync(out, {recursive:true});
    const ticks = LOOP_MS * FPS / 1000;
    assert.ok(Number.isInteger(ticks));
    for (let i=0; i<ticks; i++) {
      fs.writeFileSync(path.join(out, String(i).padStart(3,'0') + '.svg'), frame(i*1000/FPS));
    }
    console.log('Wrote ' + ticks + ' frames at ' + FPS + ' fps.');
  } else {
    console.log('Floor pin, airborne clearance, and loop seam checks passed.');
  }
}
module.exports = { poseAt, frame, verify, FPS, LOOP_MS };
