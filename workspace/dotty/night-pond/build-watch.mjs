import {readFileSync} from 'node:fs';

const read = (name, encoding) => readFileSync(new URL(name, import.meta.url), encoding);
let html = read('watch.template.html', 'utf8');
for (const [token, asset] of [
  ['@@SVG@@', read('pond.svg', 'utf8').trimEnd()],
  ['@@MP3@@', read('night-pond.mp3').toString('base64')],
]) {
  if (html.split(token).length !== 2) throw Error('Expected one slot: ' + token);
  html = html.replace(token, () => asset);
}
process.stdout.write(html);
