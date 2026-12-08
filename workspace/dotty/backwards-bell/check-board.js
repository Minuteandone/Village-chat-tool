"use strict";
const {readFileSync}=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const assert=require("node:assert/strict");
const {trace,PUZZLES}=require("./bell.js");
function verifyBoard(html, execute, assert, trace, PUZZLES) {
  class Node {
    constructor() { this.children=[];this.attributes={};this.listeners={};this.style={setProperty:(k,v)=>{this.style[k]=v;}}; }
    appendChild(n){this.children.push(n);}
    replaceChildren(){this.children=[];}
    setAttribute(k,v){this.attributes[k]=v;}
    addEventListener(k,fn){(this.listeners[k]??=[]).push(fn);}
    event(k){for(const fn of this.listeners[k]??[]) fn();}
  }
  const ids=["back","next","reset","room","columns","previous","current","goal","meter","status","probe-row","probe-col","probe-result"];
  const nodes=Object.fromEntries(ids.map(id=>[id,new Node()]));
  for(const id of ids) assert(html.includes('id="'+id+'"'));
  const document={getElementById:id=>nodes[id],createElement:()=>new Node()};
  execute([...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).join("\n"),document);
  function oracle(a,b){return [...a].map((v,i)=>[v,b[i-1],b[i+1]].filter(x=>x==="#").length%2?"#":".").join("");}
  function compare(beat,original,changed){
    assert.equal(nodes.meter.textContent,"Beat "+beat+" / "+limit);
    for(const [j,which] of ["previous","current"].entries()){
      nodes["probe-row"].value=which;
      nodes["probe-row"].event("change");
      for(let i=0;i<width;i++){
        nodes["probe-col"].value=String(i+1);
        nodes["probe-col"].event("change");
        const altered=changed.map((r,k)=>k!==j?r:r.slice(0,i)+(r[i]==="#"?".":"#")+r.slice(i+1));
        const next=oracle(...changed), altNext=oracle(...altered);
        const list=[...next].flatMap((x,k)=>x===altNext[k]?[]:[(k+1)+" ("+(altNext[k]==="#"?"rings":"goes quiet")+")"]);
        const line="At beat "+(beat+1)+": Changed columns: "+list.join(", ")+"."+
          (beat===limit?" This is beyond the final beat.":"");
        assert.equal(nodes["probe-result"].textContent,line);
      }
    }
    assert.equal(nodes.meter.textContent,"Beat "+beat+" / "+limit);
    for(const [row,j] of [["previous",0],["current",1]]){
      const n=nodes[row];
      assert.equal(n.style["--n"],width);
      assert.equal(n.children.length,width);
      for(const [i,c] of n.children.entries()){
        const on=changed[j][i]==="#";
        const differs=original[j][i]!==changed[j][i];
        assert.equal(c.textContent,on?"●":"○");
        assert.equal(c.className.split(" ").includes("changed"),differs);
        assert.equal(c.attributes["aria-label"].endsWith(", changed"),differs);
      }
    }
  }
  let width,limit;
  for(const [i,p] of PUZZLES.entries()){
    nodes.room.value=String(i);nodes.room.event("change");
    limit=p.targetBeat;width=p.target.length;
    assert.equal(nodes["probe-col"].children.length,width);
    assert.equal(nodes["probe-col"].value,"1");
    assert.equal(nodes["probe-row"].value,"previous");
    assert.equal(nodes.goal.children.map(x=>x.textContent==="●"?"#":".").join(""),p.target);
    assert.equal(nodes.next.attributes["aria-disabled"],"true");
    const [,a,b]=trace(p.faulty);
    compare(limit,[a,b],[a,b]);
    nodes.current.children[0].event("click");
    assert.match(nodes.status.textContent,/Rewind/);
    let original=[a,b];
    for(let t=limit-1;t>=0;t--){
      nodes.back.event("click");original=[oracle(original[1],original[0]),original[0]];
      compare(t,original,original);
    }
    assert(nodes.previous.children.every(n=>n.tabIndex===0));
    const wrong=nodes.previous.children[0];
    wrong.event("click");
    assert.equal(wrong.attributes["aria-disabled"],"true");
    assert.match(nodes.status.textContent,/1 changed bell/);
    nodes.current.children[0].event("click");
    assert.match(nodes.status.textContent,/1 changed bell/);
    for(let t=0;t<limit;t++) nodes.next.event("click");
    assert.match(nodes.status.textContent,/Not quite/);
    nodes.reset.event("click");
    compare(limit,[a,b],[a,b]);
    for(let t=0;t<limit;t++) nodes.back.event("click");
    const [row,idx]=i===0?["previous",2]:["current",1];
    nodes[row].children[idx].event("click");
    const j=row==="previous"?0:1;
    let changed=original.map((r,k)=>k===j?r.slice(0,idx)+(r[idx]==="#"?".":"#")+r.slice(idx+1):r);
    compare(0,original,changed);
    for(let t=1;t<=limit;t++){
      nodes.next.event("click");
      original=[original[1],oracle(...original)];changed=[changed[1],oracle(...changed)];
      compare(t,original,changed);
    }
    assert.match(nodes.status.textContent,/Tuned!/);
    nodes.back.event("click");
    compare(limit-1,[oracle(original[1],original[0]),original[0]],[oracle(changed[1],changed[0]),changed[0]]);
    nodes.next.event("click");
    assert.match(nodes.status.textContent,/Tuned!/);
  }
}

verifyBoard(readFileSync(path.join(__dirname,"backwards-bell.html"),"utf8"),(script,document)=>vm.runInNewContext(script,{document}),assert,trace,PUZZLES);
console.log("Board handlers: all three wins, wrong repair, locked edits, exact forward and backward difference marks, room changes, reset, and every one-beat probe against an independent oracle.");
