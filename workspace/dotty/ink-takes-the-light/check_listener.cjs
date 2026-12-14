"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm");
const html=fs.readFileSync("listen.html","utf8");
const audio=Buffer.from(html.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1],"base64");
assert.deepEqual(audio,fs.readFileSync("ink-takes-the-light.mp3"));
assert(!/<audio\b[^>]*\bautoplay\b/.test(html));
const prints=[
  ["..#.",".##.","....","...."],[".##.","....","....","...."],
  [".#.#","..#.","....","...."],["#..#",".##.","....","...."],
  ["#..#",".##.",".#..","##.."],["#..#",".##.",".##.","####"]
];
const buttonsHtml=[...html.matchAll(/<button class="print"[^>]*>.*?<\/button>/g)].map(m=>m[0]);
assert.equal(buttonsHtml.length,6);
for(const [i,button] of buttonsHtml.entries()){
  const pixels=[...button.matchAll(/class="pixel([^"]*)"/g)].map(x=>x[1]);
  assert.equal(pixels.length,16);
  for(let j=0;j<16;j++){
    const ink=prints[i].join("")[j]==="#";
    const past=i>0&&prints[i-1].join("")[j]==="#";
    assert.equal(pixels[j],ink?(past?" ink":" ink fresh"):"");
  }
}
class El{
  constructor(){this.ev={};this.attrs={};this.hot=false;this.classList={toggle:(_,v)=>this.hot=v};}
  addEventListener(name,fn){this.ev[name]=fn;}
  setAttribute(k,v){this.attrs[k]=v;}
  removeAttribute(k){delete this.attrs[k];}
}
const buttons=Array.from({length:6},()=>new El());
const rows=buttons.map(b=>{b.disabled=true;const arr=Array.from({length:4},()=>new El()); b.querySelectorAll=()=>arr;return arr;});
const ids={audio:new El(),cue:new El(),rack:new El()};
const source=new El();
ids.audio.querySelector=()=>source;
ids.rack.querySelectorAll=()=>buttons;
Object.assign(ids.audio,{currentTime:0,readyState:0,paused:true,ended:false});
let count=0;
const callbacks=new Map();
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0],{
  document:{getElementById:id=>ids[id]},
  requestAnimationFrame:fn=>{const n=++count;callbacks.set(n,fn);return n;},
  cancelAnimationFrame:n=>callbacks.delete(n)
});
buttons[4].ev.click();
assert.equal(ids.audio.currentTime,0);
ids.audio.ev.loadedmetadata();
for(const [i,b] of buttons.entries()){
  assert.equal(b.disabled,false);
  b.ev.click();
  assert.equal(ids.audio.currentTime,i*2);
  assert.equal(ids.audio.paused,true);
  assert.equal(b.attrs["aria-current"],"true");
}
for(let beat=0;beat<24;beat++){
  for(const offset of [0,.49]){
    ids.audio.currentTime=beat*.5+offset;
    ids.audio.ev.timeupdate();
    const h=Math.floor(beat/4), row=beat%4;
    rows.flat().forEach((el,j)=>assert.equal(el.hot,j===beat));
    const notes=["D3","A3","C4","E4"].filter((_,j)=>prints[h][row][j]==="#");
    assert.equal(ids.cue.textContent,`Impression ${h+1}, row ${row+1} · ${notes.join(", ")||"rest"}`);
  }
}
ids.audio.paused=false;ids.audio.currentTime=1;
ids.audio.ev.playing();ids.audio.ev.playing();assert.equal(callbacks.size,1);
const [id,callback]=[...callbacks][0];callbacks.delete(id);
ids.audio.currentTime=1.5;callback();assert.equal(rows[0][3].hot,true);
ids.audio.ev.waiting();assert.equal(callbacks.size,0);
ids.audio.currentTime=12;ids.audio.ev.seeked();
assert(rows.flat().every(x=>!x.hot));assert.match(ids.cue.textContent,/Dry print/);
source.ev.error();assert(buttons.every(b=>b.disabled));assert.match(ids.cue.textContent,/could not load/);
console.log("Ink Takes the Light: exact MP3, six prints, 48 time positions, silent jumps, and audio lifecycle verified.");
