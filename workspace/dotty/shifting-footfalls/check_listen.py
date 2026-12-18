"""Verify every embedded recording and every centisecond of cursor mapping."""
import base64
import json
import re
import subprocess
from build_listen import ROOT, build

page = (ROOT / 'listen.html').read_text()
assert page == build()
audio = json.loads(re.search(r'const source=(\{[^\n]+\});', page)[1])
for name, b64 in audio.items():
    assert base64.b64decode(b64,validate=True) == (ROOT / (name+'.flac')).read_bytes()
js = page.split('<script>\n', 1)[1].split('// BROWSER', 1)[0]
js = re.sub(r'const source=.*', 'const source={};', js)
subprocess.run(['node','-e',js+"""
const assert=require('node:assert/strict');
for(let t=0;t<=720;t++){
 const p=Math.min(23,Math.floor(t/30));
 assert.deepEqual(cursor(t/100),[Math.floor(p/8),p%8]);
}
console.log('Three exact embedded FLACs and 721 cursor positions checked.');
"""],check=True)
