'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const {rooms,move,search}=require('./tide.cjs');

class Element {
  constructor(id=''){
    this.id=id;this.children=[];this.attrs={};this.events={};
    this.style={setProperty(){}};this.classList={toggle(){}};
    this.textContent='';this.disabled=false;this.dataset={};
  }
  replaceChildren(){this.children=[];}
  append(child){this.children.push(child);}
  setAttribute(name,value){this.attrs[name]=String(value);}
  addEventListener(name,fn){this.events[name]=fn;}
  click(){if(!this.disabled)this.events.click();}
  focus(){this.focused=true;}
}
const byId=Object.fromEntries(['tanks','direction','count','preview','pour','undo','reset','message'].map(id=>[id,new Element(id)]));
const picks=['inlet','basin'].map(room=>{const b=new Element();b.dataset.room=room;return b;});
const doc={
  getElementById:id=>byId[id]??byId.tanks.children.find(e=>e.id===id),
  createElement:()=>new Element(),
  querySelectorAll:()=>picks
};
const html=fs.readFileSync(require('node:path').join(__dirname,'play.html'),'utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ui=vm.runInNewContext(code+'\n({preview})',{document:doc});
const norm=o=>JSON.parse(JSON.stringify(o));
let sources=0;
for(const r of Object.values(rooms)){
  for(const {state} of search(r.start).values()){
    for(let i=0;i<state.water.length;i++){
      const result=ui.preview(state,i), expected=move(state,i);
      assert.deepEqual(norm(result.next),expected);
      assert.equal(result.dest,(state.water.length+i+state.wind)%state.water.length);
      if(expected?.reversed)assert.match(result.text,/reverses/);
      if(!expected)assert.match(result.text,/blocked/);
      sources++;
    }
  }
}
const count=()=>Number(byId.count.textContent.split(': ')[1]);
const tank=i=>byId.tanks.children[i];
function play(i){
  const before=count();
  tank(i).click();
  assert.equal(count(),before);
  assert.equal(byId.pour.disabled,false);
  byId.pour.click();
  assert.equal(count(),before+1);
  assert.equal(tank(i).focused,true);
}
tank(1).click();
assert.match(byId.preview.textContent,/source is empty/);
assert.equal(count(),0);
assert.equal(byId.pour.disabled,true);
[0,1,0].forEach(play);
assert.equal(byId.message.textContent,'Dock ready.');
assert.equal(byId.pour.disabled,true);
byId.undo.click();
assert.match(byId.direction.textContent,/^Counterclockwise/);
assert.equal(count(),2);
assert.equal(byId.message.textContent,'');
picks[1].click();
[1,0,2,0,0,1,1,1,4,4].forEach(play);
assert.equal(byId.message.textContent,'Dock ready.');
picks[0].click();
assert.equal(count(),2);
picks[1].click();
assert.equal(count(),10);
byId.reset.click();
assert.equal(count(),0);
assert.equal(byId.undo.disabled,true);
picks[0].click();
assert.equal(count(),2);
console.log(sources+' previews match the terminal model; both simulated boards solve, undo and reset.');
