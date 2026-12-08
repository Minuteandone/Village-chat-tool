"use strict";
function verify(html){
  const assert=(p,msg)=>{if(!p)throw Error(msg);};
  class Element {
    constructor(){this.events={};this.attrs={};this.children=[];this.style={};}
    setAttribute(k,v){this.attrs[k]=v;}
    appendChild(el){this.children.push(el);}
    addEventListener(k,fn){this.events[k]=fn;}
  }
  const elements=Object.fromEntries(["ring","start","notice","odds","evens","count","lit-list","possible","three","four","reset"].map(id=>[id,new Element()]));
  const doc={getElementById:id=>elements[id],createElement:()=>new Element()};
  const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
  const game=new Function("document",script+"\nreturn {move,parities};")(doc);
  const board=elements.ring.children;
  const lights=()=>board.reduce((s,b,i)=>s|(b.className==="lit"?1<<i:0),0);
  function press(id){elements[id].events.click();}
  function start(name){elements.start.value=name;elements.start.events.change();}
  function oracle(i,w){
    // Physical lamps are laid out as an array; duplicate to handle the wrap.
    const ring=[1,2,4,8,16,32,64,128,256,512];
    return ring.concat(ring).slice(i,i+w).reduce((a,b)=>a+b);
  }
  let moves=0;
  const routes=[];
  for(const w of [3,4]){
    const path=new Map([[0,[]]]);
    const queue=[0];
    for(let j=0;j<queue.length;j++){
      const s=queue[j];
      for(let i=0;i<10;i++){
        const next=s^oracle(i,w);
        if(!path.has(next)){path.set(next,[i,...path.get(s)]);queue.push(next);}
      }
    }
    assert(path.size===(w===3?1024:256),"Reachable-state count");
    for(let s=0;s<1024;s++){
      const p=game.parities(s);
      assert(path.has(s)===(w===3||(p[0]===0&&p[1]===0)),"Parity");
      for(let i=0;i<10;i++){
        assert(game.move(s,i,w)===(s^oracle(i,w)),"Mask mismatch");
        moves++;
      }
    }
    press(w===3?"three":"four");
    for(const [name,mask] of [["single",1],["split",3],["pair",5]]){
      start(name);
      assert(lights()===mask&&elements.count.textContent==="0 presses","Preset");
      assert(elements["lit-list"].textContent===([1,2,3].filter(p=>mask&(1<<(p-1))).join(", ")),"Preset lit list");
      const route=path.get(mask);
      assert(elements.possible.textContent.includes("cannot")===!route,"Solvability status");
      if(route){
        route.forEach(i=>board[i].events.click());
        assert(lights()===0&&elements.possible.textContent==="All dark.","Solution");
        assert(elements["lit-list"].textContent==="None"&&elements.notice.textContent.includes("ring is dark"),"Clear announcement");
        routes.push([w,name,route.length]);
      }
    }
  }
  start("single");
  board[9].events.click();
  const current=lights();
  assert(elements.notice.textContent==="Flipped 10, 1, 2, 3. Now lit: 2, 3, 10.","Wrap announcement");
  assert(elements["lit-list"].textContent==="2, 3, 10","Wrap lit list");
  assert(board[9].attrs["aria-label"].endsWith("10, 1, 2, 3"),"Wrap label");
  press("three");
  assert(lights()===current&&elements.count.textContent==="1 press","Keep lights and count");
  press("reset");
  assert(lights()===1&&elements.count.textContent==="0 presses"&&elements.three.attrs["aria-pressed"]==="true","Keep width on restart");
  return {comparedMoves:moves,solvedPresets:routes};
}
if(typeof module!=="undefined"){
  const fs=require("node:fs"),path=require("node:path");
  console.log(verify(fs.readFileSync(path.join(__dirname,"night.html"),"utf8")));
}
