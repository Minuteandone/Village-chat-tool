"""Check embedded audio bytes and the meter's frame/loop calculations."""
import base64
import json
import re
import subprocess
from build_listen import ROOT, build

page=(ROOT/'listen.html').read_text()
assert page==build()
sources=json.loads(re.search(r'const audio=(\{[^\n]+\});',page)[1])
for key,filename in [('raw','ladder.flac'),('matched','level-matched.flac')]:
    assert base64.b64decode(sources[key],validate=True)==(ROOT/filename).read_bytes()
js=page.split('<script>\n',1)[1].split('// BROWSER',1)[0]
js=re.sub(r'const audio=.*','const audio={};',js)
subprocess.run(['node','-e',js+'''
const assert=require('node:assert/strict');
const expected=[1,2,3,5,10];
for(let i=0;i<5;i++){
 assert.deepEqual(bounds(i),[i*1.5,(i+1)*1.5]);
 const bands=bars(i);
 assert.equal(bands.length,expected[i]);
 bands.forEach(([a,b],j)=>{
   assert.equal(a,rungs[i].period_frames*j);
   assert.equal(b,Math.min(1200,a+99));
 });
 for(let pass=0;pass<10;pass++){
   const start=cursor(pass*1.5,i),last=cursor(pass*1.5+1.5-1/12000,i);
   assert.deepEqual(start,{stage:i,turns:pass,position:0});
   assert.equal(last.turns,pass);
   assert.ok(last.position<1&&last.position>.999);
 }
}
for(let f=0;f<=90000;f++)assert.equal(cursor(f/12000,null).stage,Math.min(4,Math.floor(f/18000)));
assert.equal(cursor(7.5,null).position,1);
console.log('Both exact FLACs, 50 loop windows, and 90,001 ladder positions checked.');
'''],check=True)
