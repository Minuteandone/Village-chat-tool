'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const {order,byBlocks}=require('./queue.cjs');
const html=fs.readFileSync(__dirname+'/inspect.html','utf8');
const model=html.split('<script id="puzzle-model">')[1].split('</script>')[0];
const {CASES,moved,candidates}=vm.runInNewContext(model+'\n({CASES,moved,candidates})');
let comparisons=0;
for(let bits=0;bits<256;bits++){
 const row=bits.toString(2).padStart(8,'0');
 for(let i=0;i<8;i++)for(const dir of [1,-1]){
  assert.equal(moved(row,i,dir),byBlocks(row,order(8,i,dir)).movers.length);
  comparisons++;
 }
}
assert.deepEqual(Array.from(CASES,({clues})=>{
 const [a,b]=clues.map(c=>Array.from(candidates(c)));
 assert(a.length>=2&&b.length>=2,'both slips must be needed');
 const intersection=a.filter(i=>b.includes(i));
 assert.equal(intersection.length,1,'one possible shared starting slot');
 return intersection[0];
}),[7,0,2,6]);
console.log(comparisons+' queue comparisons; both slips needed and one answer in each of four cases.');
