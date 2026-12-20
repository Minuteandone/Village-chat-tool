'use strict';
const assert=require('node:assert/strict');
const ahead=(i,n)=>(i+1)%n;
const behind=(i,n)=>(i+n-1)%n;
const order=(n,seam,dir)=>Array.from({length:n},(_,k)=>(seam+dir*k+n)%n);
const rotate=(row,k)=>row.slice(row.length-k)+row.slice(0,row.length-k);

function apply(row,movers) {
  const after=[...row];
  for(const i of movers) after[i]='0';
  for(const i of movers) after[ahead(i,row.length)]='1';
  return {row:after.join(''),movers:[...movers].sort((a,b)=>a-b)};
}

function parallel(row) {
  const starts=[...row].flatMap((v,i)=>v==='1'&&row[ahead(i,row.length)]==='0'?[i]:[]);
  return apply(row,starts);
}

function sweep(row,sequence) {
  const live=[...row], movers=[];
  for(const i of sequence) {
    const j=ahead(i,row.length);
    // Only starting positions may take a turn, so nobody moves twice.
    if(row[i]==='1'&&live[j]==='0') {
      live[i]='0'; live[j]='1'; movers.push(i);
    }
  }
  return {row:live.join(''),movers:movers.sort((a,b)=>a-b)};
}

function byBlocks(row,sequence) {
  const n=row.length,movers=[];
  const rank=[]; sequence.forEach((p,i)=>{rank[p]=i;});
  for(let head=0;head<n;head++) {
    if(row[head]!=='1'||row[ahead(head,n)]!=='0')continue;
    movers.push(head);
    for(let prev=head, i=behind(prev,n);row[i]==='1'&&rank[i]>rank[prev];prev=i,i=behind(i,n)) movers.push(i);
  }
  return apply(row,movers);
}

function *perms(list, prefix=[]) {
  if(!list.length){yield prefix;return;}
  for(let i=0;i<list.length;i++) yield *perms([...list.slice(0,i),...list.slice(i+1)],[...prefix,list[i]]);
}

function verify() {
  let rows=0,sweeps=0,permuted=0;
  const sizes=[];
  for(let n=3;n<=12;n++){
    const limits=[0,0], comparisons=[0,0];
    for(let state=0;state<2**n;state++){
      const row=state.toString(2).padStart(n,'0'), base=parallel(row);
      rows++;
      const count=(s)=>[...s].filter(v=>v==='1').length;
      assert.equal(count(base.row),count(row));
      for(let seam=0;seam<n;seam++) {
        for(const [k,dir] of [1,-1].entries()) {
          const scan=order(n,seam,dir), result=sweep(row,scan), proof=byBlocks(row,scan);
          assert.deepEqual(result,proof);
          assert.equal(count(result.row),count(row));
          assert(result.movers.length>=base.movers.length);
          if(result.row!==base.row) comparisons[k]++;
          limits[k]=Math.max(limits[k],result.movers.length-base.movers.length);
          const q=rotate(row,1);
          assert.equal(sweep(q,order(n,(seam+1)%n,dir)).row,rotate(result.row,1));
          assert.equal(parallel(q).row,rotate(base.row,1));
          sweeps++;
        }
      }
      if(n<=7)for(const scan of perms(order(n,0,1))){
        assert.deepEqual(sweep(row,scan),byBlocks(row,scan));
        permuted++;
      }
    }
    assert.equal(comparisons[0],n*2**(n-3));
    assert.deepEqual(limits,[1,n-2]);
    sizes.push({slots:n,rows:2**n,scans_per_direction:n*2**n,
      differs_from_parallel:comparisons,max_extra_moves:limits});
  }
  return {rows,sweeps,permuted,sizes};
}

module.exports={parallel,sweep,byBlocks,order,verify};
if(require.main===module){
  const row=process.argv[2]||'11110000';
  if(row==='--verify')console.log(JSON.stringify(verify(),null,2));
  else {
    const n=row.length,seam=Number(process.argv[3]??n-1);
    if(!/^[01]{3,20}$/.test(row)||!Number.isInteger(seam)||seam<0||seam>=n){
      console.error('Usage: node queue.cjs [3–20 binary slots] [first slot, 0-based] | --verify');process.exitCode=2;
    }else {
      console.log('start     '+row+'  (1 courier, 0 gap; right wraps to left)');
      for(const [name,result] of [['snapshot',parallel(row)],['ascending',sweep(row,order(n,seam,1))],['descending',sweep(row,order(n,seam,-1))]]){
        console.log(name.padEnd(11)+result.row+'  moves: '+result.movers.length+'  starting slots: '+result.movers.join(', '));
      }
    }
  }
}
