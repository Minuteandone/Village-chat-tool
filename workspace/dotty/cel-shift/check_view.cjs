"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm"),zlib=require("node:zlib");
const page=fs.readFileSync(__dirname+"/compare.html","utf8"),nodes={};
const ctx={document:{getElementById:k=>nodes[k]??={attrs:{},setAttribute(key,v){this.attrs[key]=String(v);}}}};
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0]+"\nglobalThis.model=data;",ctx);
const {frames,report,masks}=ctx.model;
assert.equal(frames.length,4);
function samplePixels(i,encoded){
  const b=fs.readFileSync(__dirname+"/sample/0"+(i+1)+".png");
  assert.deepEqual(b,Buffer.from(encoded,"base64"));
  assert.equal(b.readUInt32BE(16),112);assert.equal(b.readUInt32BE(20),88);
  assert.equal(b[24],8);assert.equal(b[25],6);assert.equal(b[28],0);
  const chunks=[];
  for(let offset=8;offset+12<=b.length;){
    const n=b.readUInt32BE(offset),tag=b.toString("ascii",offset+4,offset+8);
    if(tag==="IDAT")chunks.push(b.subarray(offset+8,offset+8+n));
    offset+=n+12;
  }
  const raw=zlib.inflateSync(Buffer.concat(chunks));
  assert.equal(raw.length,449*88);
  return Array.from({length:88},(_,y)=>{
    assert.equal(raw[y*449],0);
    return Array.from({length:112},(_,x)=>{
      const p=raw.readUInt32BE(y*449+1+4*x);
      return p%256?p:0;
    });
  });
}
const rgba=frames.map((v,i)=>samplePixels(i,v));
function expected(pair,dx,dy){
  const out=new Set();
  for(let y=0;y<88;y++)for(let x=0;x<112;x++){
    const p=rgba[pair][y][x],q=rgba[pair+1][y+dy]?.[x+dx]??0;
    if(p!==q)out.add(y*112+x);
  }
  return out;
}
function observed(path){
  const out=new Set();
  for(const [,x,y,n,neg] of path.matchAll(/M(\d+) (\d+)h(\d+)v1h-(\d+)z/g)){
    assert.equal(n,neg);
    for(let i=0;i<+n;i++){
      assert(+x+i<112&&+y<88);out.add(+y*112+ +x+i);
    }
  }
  return out;
}
let checked=0;
function check(pair,align,n){
  const [dx,dy]=align?report.transitions[pair].delta:[0,0];
  assert.equal(nodes.after.attrs.transform,"translate("+(-dx)+" "+(-dy)+")");
  const points=observed(nodes.mask.attrs.d),wanted=expected(pair,dx,dy);
  assert.deepEqual(points,wanted);assert.equal(points.size,n);
  assert.equal(nodes.before.attrs.href,"data:image/png;base64,"+frames[pair]);
  assert.equal(nodes.after.attrs.href,"data:image/png;base64,"+frames[pair+1]);
  assert.equal(nodes.ghost.attrs.href,nodes.before.attrs.href);
  assert.equal(nodes[align?"aligned":"canvas"].attrs["aria-pressed"],"true");
  assert(nodes.status.textContent.startsWith(n.toLocaleString("en-US")+" changed pixels"));
  checked++;
}
check(0,false,2958);
nodes.aligned.onclick();check(0,true,0);
nodes["pair-1"].onclick();check(1,true,88);
nodes.canvas.onclick();check(1,false,88);
nodes.aligned.onclick();nodes["pair-2"].onclick();check(2,false,37);
assert(nodes.aligned.disabled);assert.match(nodes.status.textContent,/no exact alignment/);
nodes.aligned.onclick();assert.equal(nodes.canvas.attrs["aria-pressed"],"true");
assert.equal(masks[2].aligned,null);
console.log("Exact PNG embeds and all "+checked+" comparison views checked pixel-for-pixel.");
