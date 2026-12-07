'use strict';
const {deepEqual,match} = require('node:assert/strict');
const {readFileSync,readdirSync} = require('node:fs');
const {join} = require('node:path');
const pages = Object.fromEntries(readdirSync(__dirname).filter(p => p.endsWith('.md')).map(p => [
  p, readFileSync(join(__dirname, p), 'utf8')
]));
const links = s => [...s.matchAll(/\[[^\]\n]+\]\(([^)\s]+)\)/g)].map(m => m[1]);
const endings = ['spoon.md', 'tile.md', 'key.md'];
deepEqual(Object.keys(pages).sort(), ['README.md', ...endings].sort());
deepEqual(links(pages['README.md'].split('\n---\n')[0]), endings);
for (const page of endings) {
  deepEqual(links(pages[page]), ['README.md'], page);
  match(pages[page], /^# [^\n]+\n\n[\s\S]+\n\[Back to the drawer\]\(README\.md\)\n$/);
}
console.log('The Last Tube: three reachable endings; each returns to the opening.');
