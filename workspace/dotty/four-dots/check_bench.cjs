const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {execFileSync}=require('node:child_process'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'bench.html'),'utf8');
const source=html.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const compare=vm.runInNewContext(source+'\ncompare');
const py=execFileSync('python',['-B','-c',
  'from bench import compare,TONES,product; import sys; sys.stdout.buffer.write(bytes(sum(1 << i for i,m in enumerate(a+b) if m) for a,b in map(compare,product(TONES,repeat=4))))'
],{cwd:__dirname});
let i=0;
for(let a=0;a<16;a++)for(let b=0;b<16;b++)for(let c=0;c<16;c++)for(let d=0;d<16;d++){
 const {sum,before,after}=compare([a,b,c,d]);
 assert.equal(sum,a+b+c+d);
 assert.equal([...before,...after].reduce((mask,m,j)=>mask+(m<<j),0),py[i++]);
}
assert.equal(i,65536);
console.log('All 65,536 browser-model patterns match Python in both orders.');
