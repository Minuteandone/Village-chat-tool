import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const read = name => readFileSync(new URL(name, import.meta.url));
const html = read('watch.html').toString();
const payload = html.match(/data:audio\/mpeg;base64,([^"]+)/)[1];
assert.deepEqual(Buffer.from(payload, 'base64'), read('night-pond.mp3'));
assert.ok(html.includes(read('pond.svg').toString().trimEnd()));
assert.doesNotMatch(html, /(?:src|href)=["']https?:/);
assert.match(html, /audio[^>]*controls loop/);
assert.match(html, /animation-play-state: paused/);
assert.match(html, /prefers-reduced-motion: reduce\)\s*\{[^}]*animation: none/);

function target(fields) {
  const events = new Map();
  return { ...fields,
    addEventListener(type, callback) {
      events.set(type, [...(events.get(type) ?? []), callback]);
    },
    fire(type) { for (const f of events.get(type) ?? []) f(); },
  };
}

let frameId = 0;
const frames = new Map();
const animation = {currentTime: -100};
const media = target({matches:false});
const audio = target({currentTime:0, paused:true, ended:false, duration:NaN});
const buttons = ['2.65','10.65','18.65'].map(time => target({dataset:{time}, disabled:true}));
const status = {hidden:true};
const scene = {getAnimations: ({subtree}) => { assert.ok(subtree); return [animation]; }};
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1], {
  document: {
    querySelector: key => ({'#scene':scene, '#score':audio, '#status':status})[key],
    querySelectorAll: () => buttons,
  },
  matchMedia: () => media,
  requestAnimationFrame: f => { frames.set(++frameId, f); return frameId; },
  cancelAnimationFrame: id => frames.delete(id),
});

assert.equal(animation.currentTime, 0);
assert.ok(buttons.every(b => b.disabled));
audio.duration = 24;
audio.fire('loadedmetadata');
for (const b of buttons) {
  assert.equal(b.disabled, false);
  b.fire('click');
  assert.equal(animation.currentTime, Number(b.dataset.time)*1000);
}
assert.equal(frames.size, 0);
audio.paused = false;
audio.fire('play');
audio.fire('playing');
assert.equal(frames.size, 1);
for (const cue of [3.08,4.28,11.08,12.28,19.08,20.28,23.998,.04]) {
  audio.currentTime = cue;
  const [[id, run]] = frames;
  frames.delete(id);
  run();
  assert.equal(animation.currentTime, cue*1000);
  assert.equal(frames.size, 1);
}
media.matches = true;
media.fire('change');
assert.equal(frames.size, 0);
audio.currentTime = 16;
audio.fire('seeking');
assert.equal(animation.currentTime, 40);
media.matches = false;
media.fire('change');
assert.equal(animation.currentTime, 16000);
assert.equal(frames.size, 1);
audio.paused = true;
audio.fire('pause');
assert.equal(frames.size, 0);
audio.fire('error');
assert.equal(status.hidden, false);
assert.ok(buttons.every(b => b.disabled));
console.log('Embedded bytes, six cue positions, wrap, seeks, pause, reduced motion, and media error passed');
