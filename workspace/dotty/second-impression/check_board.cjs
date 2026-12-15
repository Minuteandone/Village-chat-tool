"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {createHash}=require("node:crypto"),{execFileSync}=require("node:child_process");
function el(){return {children:[],attrs:{},textContent:"",className:"",append(a){this.children.push(a);},setAttribute(k,v){this.attrs[k]=String(v);}};}
const ids={};const ctx={document:{getElementById:id=>ids[id]??=el(),createElement:el}};
const page=fs.readFileSync(__dirname+"/play.html","utf8");
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0]+
 "\n;globalThis.api={transfer,MODEL,paper:()=>paper};",ctx);
const {transfer,MODEL,paper}=ctx.api;
const keys=Object.keys(MODEL.stamps);
const h=createHash("sha256");
let total=0;
function census(sheet,left,depth){
  if(!depth){h.update(sheet);total++;return;}
  for(const name of left){
    const rem=left.filter(n=>n!==name);
    for(let t=0;t<4;t++)for(let y=0;y<3;y++)for(let x=0;x<3;x++)
      census(transfer(sheet,name,t,y,x),rem,depth-1);
  }
}
for(let n=1;n<=3;n++)census(MODEL.start,keys,n);
const py=`
from hashlib import sha256
from itertools import permutations, product
from press import mask, press, rows_of, START, OPTIONS
h=sha256()
for n in range(1,4):
    def walk(sheet,left,depth):
        if not depth:
            h.update("".join(rows_of(sheet)).encode())
            return
        for name in left:
            for move in OPTIONS[name]:
                walk(press(sheet,move),[k for k in left if k!=name],depth-1)
    walk(mask(START),list(OPTIONS),n)
print(h.hexdigest())
`;
assert.equal(h.digest("hex"),execFileSync(process.argv[2]||"python3",["-B","-c",py],{cwd:__dirname,encoding:"utf8"}).trim());
assert.equal(total,287820);
const click=(el)=>{assert(!el.disabled);el.onclick();};
function select(k,t,y,x){
  click(ids.stamps.children[keys.indexOf(k)]);
  for(let j=0;j<t;j++)click(ids.rotate);
  click(ids.positions.children[3*y+x]);
  const prev=transfer(paper(),k,t,y,x);
  ids.sheet.children.forEach((el,i)=>assert.equal(el.textContent,paper()[i]===prev[i]?"":prev[i]==="#"?"+":"−"));
  return prev;
}
assert.equal(paper(),MODEL.start);
const prev=select("B",0,0,2);
assert.equal(paper(),MODEL.start);
click(ids.press);assert.equal(paper(),prev);assert(ids.stamps.children[1].disabled);
click(ids.undo);assert.equal(paper(),MODEL.start);assert(!ids.stamps.children[1].disabled);
for(const [k,t,y,x] of [["B",0,0,2],["A",3,1,2],["C",1,2,2]]){
  const result=select(k,t,y,x);click(ids.press);assert.equal(paper(),result);
}
assert.equal(paper(),MODEL.goal);assert.match(ids.status.textContent,/Proof matched/);
assert(ids.rotate.disabled&&ids.press.disabled);
click(ids.undo);assert.notEqual(paper(),MODEL.goal);
click(ids.reset);assert.equal(paper(),MODEL.start);assert(ids.undo.disabled);
for(const k of keys){select(k,0,0,0);click(ids.press);}
assert.match(ids.status.textContent,/Not a match/);assert(ids.press.disabled);
console.log(total+" browser-model histories matched Python; preview, press, undo, reset, win, and miss checked.");

// The example changes only one marked square and never touches the real board.
click(ids.reset);
const before=paper(),gameStatus=ids.status.textContent;
const seen=()=>ids["trial-grid"].children.map(el=>el.className.includes("ink")?"#":".").join("");
assert.equal(seen(),"..###...#");
assert.match(ids["trial-status"].textContent,/blank/);
click(ids["trial-ba"]);
assert.equal(seen(),"#.###...#");
assert.match(ids["trial-status"].textContent,/ink/);
assert.equal(ids["trial-ba"].attrs["aria-pressed"],"true");
assert.equal(ids["trial-grid"].children.filter(el=>el.className.includes("clash")).length,1);
click(ids["trial-ab"]);
assert.equal(seen(),"..###...#");
assert.equal(paper(),before);
assert.equal(ids.status.textContent,gameStatus);
console.log("Both scrap orders and the unchanged puzzle sheet checked.");
