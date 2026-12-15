"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict"),zlib=require("node:zlib");
const read=f=>fs.readFileSync(__dirname+"/"+f);
const script=read("compare.html").toString().split("<script>")[1].split("</script>")[0];
const nodes={};
const get=id=>nodes[id]??={attrs:{},style:{setProperty(k,v){this[k]=v;}},setAttribute(k,v){this.attrs[k]=v;}};
const ctx={document:{getElementById:get}};
vm.runInNewContext(script+"\nglobalThis.data=DATA;",ctx);
const data=ctx.data,reg=JSON.parse(read("sample/registered/alignment.json")), [w,h]=data.size;
const bytes=uri=>Buffer.from(uri.split(",")[1],"base64");
function unpack(buf){
  assert.equal(buf.readUInt32BE(16),w);assert.equal(buf.readUInt32BE(20),h);
  assert.deepEqual([...buf.subarray(24,29)],[8,6,0,0,0]);
  const parts=[];
  for(let i=8;i<buf.length;){
    const n=buf.readUInt32BE(i);
    if(buf.toString("ascii",i+4,i+8)==="IDAT")parts.push(buf.subarray(i+8,i+8+n));
    i+=12+n;
  }
  const v=zlib.inflateSync(Buffer.concat(parts));
  return Buffer.concat(Array.from({length:h},(_,y)=>{
    const i=y*(w*4+1);assert.equal(v[i],0);
    return v.subarray(i+1,i+w*4+1);
  }));
}
assert.deepEqual(Buffer.from(bytes(data.original)),read("sample/view-0.png"));
assert.deepEqual(Array.from(data.pivot),reg.pivot);
const base=unpack(bytes(data.original));
for(const [i,key] of ["sea","pennant"].entries()){
  const row=data.variants[key], buf=bytes(row.src);
  assert.deepEqual(buf,read("sample/view-"+(i+1)+".png"));
  const variant=unpack(buf);
  for(const mode of ["hook","corner"]){
    const view=row[mode],mask=unpack(bytes(view.mask)),[dx,dy]=view.shift;
    assert.deepEqual(Array.from(view.shift),mode==="hook"?[0,0]:[reg.layers[0].restored_rect[0]-reg.layers[i+1].restored_rect[0],
      reg.layers[0].restored_rect[1]-reg.layers[i+1].restored_rect[1]]);
    const moved=Buffer.alloc(variant.length);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      const xx=x+dx,yy=y+dy;
      if(xx>=0&&xx<w&&yy>=0&&yy<h)variant.copy(moved,4*(yy*w+xx),4*(y*w+x),4*(y*w+x+1));
    }
    const counts={added:0,removed:0,changed:0};
    for(let k=0;k<mask.length;k+=4){
      const a=base[k+3],b=moved[k+3];
      let want=[0,0,0,0];
      if(a===0&&b!==0){counts.added++;want=[22,155,109,180];}
      if(a!==0&&b===0){counts.removed++;want=[182,28,99,205];}
      if(a&&b&&base.readUInt32BE(k)!==moved.readUInt32BE(k)){counts.changed++;want=[228,166,34,175];}
      assert.deepEqual([...mask.subarray(k,k+4)],want);
    }
    assert.deepEqual({...view.counts},counts);
    get(key).onclick();get(mode).onclick();
    assert.equal(get("variant").src,row.src);
    assert.equal(get("mask").src,view.mask);
    assert.equal(get("right").style["--hx"],(100*(data.pivot[0]+dx)/w)+"%");
  }
}
get("sea").onclick();get("corner").onclick();
assert.match(get("result").textContent,/9 px right/);
get("mask-toggle").onclick();assert.equal(get("mask").hidden,false);
get("hook").onclick();assert.match(get("result").textContent,/Hooks line up/);
get("mask-toggle").onclick();assert.equal(get("mask").hidden,true);
console.log("42,400 exact mask pixels, all four views, fixed hook and mask controls checked.");
