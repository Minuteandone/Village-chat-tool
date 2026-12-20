'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const {parallel,sweep,order}=require('./queue.cjs');
const code=fs.readFileSync(__dirname+'/play.html','utf8').split('<script id="queue-engine">')[1].split('</script>')[0];
const trace=vm.runInNewContext(code+'\ntrace');
let rows=0,sweeps=0,frames=0;
const pop=s=>s.replace(/0/g,'').length;
for(let n=3;n<=12;n++)for(let key=0;key<2**n;key++){
 const row=key.toString(2).padStart(n,'0'), total=pop(row), base=parallel(row);
 const snapshots=trace(row,n-1,'snapshot').frames;
 assert.equal(snapshots.at(-1).row,base.row);
 assert.equal(snapshots.at(-1).moved,base.movers.length);
 rows++;
 for(let seam=0;seam<n;seam++)for(const [dir,mode] of [[1,'ascending'],[-1,'descending']]){
   const scan=order(n,seam,dir), result=trace(row,seam,mode);
   assert.equal(result.order.join(),scan.join());
   assert.equal(result.frames[0].row,row);
   for(let j=1;j<=n;j++){
     const f=result.frames[j], expected=sweep(row,scan.slice(0,j));
     assert.equal(f.i,scan[j-1]);assert.equal(f.row,expected.row);
     assert.equal(f.moved,expected.movers.length);assert.equal(pop(f.row),total);
     frames++;
   }
   sweeps++;
 }
}
console.log({rows,sweeps,frames});
