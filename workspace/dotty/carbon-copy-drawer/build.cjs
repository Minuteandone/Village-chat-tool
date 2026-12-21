'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
const template=read('play.template');
const spec=JSON.parse(read('case.json'));
const html=template.replace('/*__CASE__*/null',JSON.stringify(spec));
const body=html.match(/function fits\(row,choice\)\{[\s\S]*?\n\}/)[0];
const fits=vm.runInNewContext(body+'\nfits',{spec});
const permutations=(a,p=[])=>a.length?a.flatMap(v=>permutations(a.filter(x=>x!==v),[...p,v])):[p];
const valid=[];
let n=0;
for(const row of permutations(spec.objects))for(let card=1;card<=spec.cards.length;card++){
  n++;
  if(fits(row,card))valid.push([row,card]);
}
assert.equal(n,720);
assert.deepEqual(valid,[[['Button','Key','Whistle','Marble','Feather'],6]]);
if(process.argv.includes('--check'))assert.equal(read('play.html'),html);
else fs.writeFileSync(path.join(__dirname,'play.html'),html);
console.log('720 tray submissions checked; exactly one succeeds.');
