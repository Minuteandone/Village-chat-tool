"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const read=f=>fs.readFileSync(__dirname+"/"+f);
const page=read("read.html").toString();
const el=(attrs={})=>({attrs,textContent:"",hidden:true,getAttribute(n){return this.attrs[n];},setAttribute(n,v){this.attrs[n]=String(v);}});
const src=name=>"data:image/png;base64,"+read(name).toString("base64");
const art=el({src:src("empty-chair.png"),alt:"Two hands hold a mustard-colored shoe. Its pale lace loops around one finger."});
const startAlt=art.attrs.alt,button=el({"aria-pressed":"false"});
const caption=el(),status=el();
const elements={"lace-image":art,"lace-switch":button,"lace-caption":caption,"lace-status":status};
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{document:{getElementById:i=>elements[i]}});
assert.equal(button.hidden,false);
for(let i=0;i<24;i++){
  button.onclick();
  const loose=i%2===0;
  assert.equal(button.attrs["aria-pressed"],String(loose));
  assert.equal(art.attrs.src,src(loose?"empty-chair-loose.png":"empty-chair.png"));
  if(loose)assert.match(art.attrs.alt,/falls loosely/);
  else assert.equal(art.attrs.alt,startAlt);
  assert.equal(caption.textContent,status.textContent);
  assert.match(status.textContent,loose?/hangs loose/:/looped around/);
}
console.log("24 lace switches matched both exact image sources, captions, alt text and pressed state.");
