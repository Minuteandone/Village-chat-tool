'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {rooms,make,validate}=require('./keeper.cjs');
const script=fs.readFileSync(__dirname+'/play.html','utf8').split('<script id="lamp-engine">')[1].split('</script>')[0];
const b=vm.runInNewContext(script+'\n({WINGS,makeWing,move,win})');
let states=0,choices=0,legal=0;
for(const name of Object.keys(rooms)){
 const term=make(rooms[name]),wing=b.makeWing(b.WINGS[name]);
 assert.equal(wing.start.at,term.summary(term.start).room);
 assert.equal(wing.start.mask,Math.floor(term.start/term.n));
 for(let key=0;key<term.total;key++){
  const state={at:term.cells[key%term.n],mask:Math.floor(key/term.n)};
  assert.equal(b.win(wing,state),key===term.goal);states++;
  for(const [i,to] of term.cells.entries()){
   const got=b.move(wing,state,to), want=term.move(key,i);
   assert.equal(got===null,want===null);
   if(got){ assert.equal(got.at,to);assert.equal(got.mask*term.n+i,want);legal++; }
   choices++;
  }
 }
 let s=wing.start,route=validate(name).route;
 for(const letter of route)s=b.move(wing,s,letter);
 assert(b.win(wing,s));
 console.log(name,route);
}
console.log({states,choices,legal});
