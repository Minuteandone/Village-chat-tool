const assert=require("node:assert/strict");
const vm=require("node:vm");
const {readFileSync}=require("node:fs");
const html=readFileSync("read.html","utf8");
const source=html.split("<script>")[1].split("</script>")[0];
const attrs={"aria-pressed":"true"};
let press;
const elems={
  "lamp-control":{hidden:true,setAttribute:(k,v)=>attrs[k]=v,
    addEventListener:(name,f)=>{assert.equal(name,"click");press=f;}},
  "beam-on":{hidden:false},
  "beam-off":{hidden:true},
  "lamp-status":{textContent:"Beam on."}
};
vm.runInNewContext(source,{document:{getElementById:id=>elems[id]}});
assert.equal(elems["lamp-control"].hidden,false);
for(let count=1;count<=20;count++){
  press();
  const lit=count%2===0;
  assert.equal(elems["beam-on"].hidden,!lit);
  assert.equal(elems["beam-off"].hidden,lit);
  assert.equal(attrs["aria-pressed"],String(lit));
  assert.equal(elems["lamp-status"].textContent,lit?"Beam on.":"Beam off.");
}
console.log("Lighthouse: 20 beam switches kept the visible plate, button state and status in sync.");
