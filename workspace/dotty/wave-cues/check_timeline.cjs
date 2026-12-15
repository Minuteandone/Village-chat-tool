"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const read=f=>fs.readFileSync(__dirname+"/"+f),html=read("listen.html").toString();
const data=JSON.parse(read("demo.json")),decks=[...html.matchAll(/<section class="deck".*?<\/section>/gs)];
const players=[],cursors={},clock=new Map();let seq=0;
for(const [i,[key,mix]] of Object.entries(data.mixes).entries()){
  const body=decks[i][0],src=body.match(/src="data:audio\/mpeg;base64,([^"]+)"/)[1];
  assert.deepEqual(Buffer.from(src,"base64"),read(key+".mp3"));
  for(const [name,clip] of Object.entries(mix.clips)){
    const match=body.match(new RegExp("clip "+name+'" style="--begin:([0-9.]+)%;--length:([0-9.]+)%'));
    assert.equal(+match[1]*data.preview_frames/100,clip.first_sample);
    assert.equal(+match[2]*data.preview_frames/100,clip.frames);
    assert(body.includes(name[0].toUpperCase()+name.slice(1)+": "+clip.first_sample/data.preview_sample_rate+" s"));
  }
  const listener={};
  players.push({id:key,paused:true,ended:false,currentTime:0,addEventListener(k,f){listener[k]=f;},fire(k){listener[k]();},pause(){this.paused=true;this.fire("pause");}});
  cursors["cursor-"+key]={style:{setProperty(k,v){this[k]=v;}}};
}
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0],{
  document:{querySelectorAll:()=>players,getElementById:k=>cursors[k]},
  requestAnimationFrame:f=>{clock.set(++seq,f);return seq;},
  cancelAnimationFrame:k=>clock.delete(k),
});
const [a,b]=players;
a.currentTime=.5;a.fire("seeking");assert.equal(cursors["cursor-"+a.id].style["--at"],"40%");
a.paused=false;a.fire("play");a.fire("play");assert.equal(clock.size,1);
b.currentTime=.75;b.paused=false;b.fire("play");
assert(a.paused);assert(!b.paused);assert.equal(clock.size,1);
const f=[...clock.values()][0];clock.clear();f();
assert.equal(cursors["cursor-"+b.id].style["--at"],"60%");assert.equal(clock.size,1);
b.currentTime=1.25;b.ended=true;b.fire("ended");assert.equal(clock.size,0);
assert.equal(cursors["cursor-"+b.id].style["--at"],"100%");
console.log("All six timeline blocks, both exact MP3 embeds, seeking, exclusive playback and the end cursor checked.");
