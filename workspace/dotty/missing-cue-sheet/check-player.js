'use strict';

// Exercise the shipped HTML script with a small DOM and audio stand-in.
// Also compare its audio buffer with the command-line WAV renderer.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const { execFileSync } = require('node:child_process');

class Element {
  constructor() {
    this.value = '';
    this.textContent = '';
    this.children = [];
    this.handlers = new Map();
    this.classes = new Set();
    this.classList = {
      remove: key => this.classes.delete(key),
      toggle: (key, enabled) => enabled ? this.classes.add(key) : this.classes.delete(key),
    };
  }
  append(el) { this.children.push(el); }
  addEventListener(event, fn) { this.handlers.set(event, fn); }
  fire(event) { return this.handlers.get(event)(); }
  focus() { this.focused = true; }
}

async function main() {
  const html = fs.readFileSync(path.join(__dirname, 'play.html'), 'utf8');
  const source = html.match(/<script>\s*([\s\S]*?)<\/script>/);
  assert.ok(source, 'The standalone HTML should have an inline script');
  const els = new Map(['cues', 'check', 'play', 'reset', 'status'].map(key => [key, new Element()]));
  const timers = new Map();
  let next = 0;
  let audio;
  let samples;
  class Audio {
    resume() { return Promise.resolve(); }
    createBuffer(channels, frames, rate) {
      assert.equal(channels, 1);
      assert.equal(rate, 22050);
      samples = new Float32Array(frames);
      return { getChannelData: () => samples };
    }
    createBufferSource() {
      audio = {
        connect() {},
        start() { this.started = true; },
        stop() { this.stopped = true; this.onended(); },
      };
      return audio;
    }
  }
  const window = {};
  vm.runInNewContext(source[1], {
    window,
    document: { createElement: () => new Element(), getElementById: id => els.get(id) },
    setTimeout(fn, delay) { timers.set(++next, { fn, delay }); return next; },
    clearTimeout(id) { timers.delete(id); },
  });
  const button = id => els.get(id).fire('click');
  const status = re => assert.match(els.get('status').textContent, re);
  const labels = els.get('cues').children;
  const slots = labels.map(label => label.children[0]);
  const write = score => [...score].forEach((cue, i) => {
    slots[i].value = cue;
    slots[i].fire('change');
  });
  assert.equal(slots.length, 8);
  button('check');
  status(/Fill all eight beats/);
  write('TTTTTTTT');
  button('check');
  status(/exactly two/);
  write('-BPT-BPT');
  button('check');
  status(/4 of 5/);
  const score = '-TBP-BPT';
  write(score);
  button('check');
  status(/recovered/);
  await button('play');
  status(/Audio is unavailable/);
  window.AudioContext = Audio;
  await button('play');
  status(/Playing all eight/);
  assert.ok(audio.started && labels[0].classes.has('active'));
  assert.deepEqual([...timers.values()].map(x => x.delay), [500, 1000, 1500, 2000, 2500, 3000, 3500]);
  [...timers.values()][2].fn();
  assert.ok(labels[3].classes.has('active') && !labels[0].classes.has('active'));

  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'cue-audio-'));
  try {
    const wavPath = path.join(dir, 'rehearsal.wav');
    execFileSync('python3', [path.join(__dirname, 'render_cues.py'), '--score=' + score, wavPath]);
    const wav = fs.readFileSync(wavPath);
    assert.equal(wav.toString('ascii', 0, 4), 'RIFF');
    // Python's wave writer uses a canonical 44-byte PCM header for this output.
    assert.equal(wav.toString('ascii', 36, 40), 'data');
    assert.equal(wav.length - 44, 2 * samples.length);
    assert.equal(samples.length, 22050 * 4);
    let maxError = 0;
    for (let i = 0; i < samples.length; i++) {
      maxError = Math.max(maxError, Math.abs(Math.round(32767 * samples[i]) - wav.readInt16LE(44 + i * 2)));
    }
    assert.ok(maxError <= 1, 'The page and the WAV renderer differ');
    console.log('Audio: all ' + samples.length + ' samples match within one PCM step.');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
  await button('play');
  status(/stopped/);
  assert.ok(audio.stopped);
  assert.equal(timers.size, 0);
  await button('play');
  audio.onended();
  status(/finished/);
  const opening = button('play');
  button('reset');
  await opening;
  status(/cleared/);
  assert.ok(slots.every(slot => slot.value === '') && slots[0].focused);
  assert.equal(timers.size, 0);
  console.log('Controls: cue counts, misses, solve, audio fallback, beat markers, stop, reset and pending audio cancellation passed.');
}
main().catch(error => { console.error(error); process.exitCode = 1; });
