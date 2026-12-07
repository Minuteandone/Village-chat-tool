"use strict";
const fs=require("node:fs"), path=require("node:path"), assert=require("node:assert/strict");
const read=name=>fs.readFileSync(path.join(__dirname,name),"utf8");
const bells="ABCDEFG";
const cords=Object.fromEntries([...read("../README.md").matchAll(/^\| ([A-G]) \| ([A-G]) \| ([A-G]) \|$/gm)]
  .map(([,b,x,y])=>[b,[x,y]]));
const starts=[...read("README.md").matchAll(/^\| (Left|Right|Shared) \| ([A-G]), `([01]{7})` \|/gm)];
assert.deepEqual(starts.map(m=>m[1]),["Left","Right","Shared"]);
function* states(bell,bits){
  for(;;){
    yield [bell,bits];
    const i=bells.indexOf(bell), k=Number(bits[i]);
    bits=bits.slice(0,i)+(1-k)+bits.slice(i+1);
    bell=cords[bell][k];
  }
}
const tracks=starts.slice(0,2).map(([,side,bell,bits])=>{
  const walk=states(bell,bits);
  return Array.from({length:7},()=>walk.next().value);
});
for(let i=0;i<5;i++)assert.notDeepEqual(tracks[0][i],tracks[1][i]);
assert.deepEqual(tracks[0].slice(5),tracks[1].slice(5));
assert.deepEqual(tracks[0][5],starts[2].slice(2));
if(process.argv[2]==="--table"){
  console.log("# State-by-state comparison\n\nSee [Two Ropes, One Run](README.md) for the audio. The seven digits in each state are the switches at A through G.\n");
  console.log("| Rings already heard | Left: next bell, switches | Right: next bell, switches |");
  console.log("|--:|:--|:--|");
  for(let i=0;i<7;i++) console.log("| "+i+" | "+tracks.map(t=>t[i][0]+", `"+t[i][1]+"`").join(" | ")+" |");
  console.log("\nAfter ring five, all seven switches and the next bell agree. With the same rules, both runs must now take the same steps.");
  process.exit();
}
assert.equal(process.argv.length,2);
const ink="#f5ecdb", muted="#c7d3df", brass="#f1ce82", blue="#a0cee5", pink="#f1b6b4";
const W=1056,H=522;
const rect=(x,y,w,h,fill,extra="")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" ${extra}/>`;
const txt=(x,y,s,size=16,more="")=>`<text x="${x}" y="${y}" font-size="${size}" ${more}>${s}</text>`;
const mid='text-anchor="middle"', bold='font-weight="700"';
const out=[
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="title desc">`,
  '<title id="title">Two Ropes, One Run: the merge</title>',
  '<desc id="desc">Two rows of bell and seven-switch states join after five rings. Both start by ringing F, but their other switches differ. The full state table is available in states.md.</desc>',
  '<defs><marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto" viewBox="0 0 6 6"><path d="M0 0L6 3L0 6z" fill="#829cb1"/></marker></defs>',
  rect(0,0,W,H,"#111c2a"),
  `<g fill="${ink}" font-family="DejaVu Sans,sans-serif">`,
  txt(40,45,"SEVEN BELLS AFTER MIDNIGHT   /   TWO ROPES, ONE RUN",13,`letter-spacing="2" fill="${brass}"`),
  txt(40,94,"The bell is the same. The switches aren’t.",39,'font-family="DejaVu Serif,serif" '+bold),
  txt(40,126,"A snapshot shows the next bell and all seven switches, before the next ring.",17,`fill="${muted}"`),
  `<path d="M40 149H1016" stroke="#597185"/>`,
];
const xs=[44,178,312,446,580], xMerged=753, xNext=894,w=111,h=94;
function arrow(d){
  out.push(`<path d="${d}" fill="none" stroke="#829cb1" stroke-width="1.7" marker-end="url(#arr)"/>`);
}
function card(id,x,y,[bell,bits],color){
  out.push(`<g id="${id}" data-bell="${bell}" data-switches="${bits}">`,
    rect(x,y,w,h,"#233649",`rx="7" stroke="${color}"`),
    txt(x+w/2,y+32,bell,26,mid+" "+bold+` fill="${color}"`));
  for(const [j,b] of [...bells].entries()){
    const cx=x+13+j*14.3, active=b===bell;
    if(active)out.push(rect(cx-6,y+60,12,23,brass,'rx="3"'));
    out.push(txt(cx,y+54,b,8,mid+` fill="${muted}"`),
      txt(cx,y+76,bits[j],12,mid+" "+bold+(active?' fill="#152234"':"")));
  }
  out.push("</g>");
}
const ys=[201,333];
for(let j=0;j<2;j++){
  const color=j===0?blue:pink;
  out.push(txt(44,ys[j]-13,j===0?"LEFT ROPE":"RIGHT ROPE",12,`letter-spacing="1.5" fill="${color}"`));
  for(let i=0;i<5;i++){
    const x=xs[i], cy=ys[j]+h/2;
    if(j===0)out.push(txt(x+w/2,174,i,13,mid+` fill="${muted}"`));
    if(i<4)arrow(`M${x+w+2} ${cy}H${xs[i+1]-5}`);
    card((j===0?"left-":"right-")+i,x,ys[j],tracks[j][i],color);
  }
}
out.push(txt(40,174,"Rings",12,`fill="${muted}"`));
arrow("M693 248 C728 248 718 314 747 314");
arrow("M693 380 C728 380 718 314 747 314");
arrow("M867 314 H889");
out.push(txt(xMerged+w/2,246,"5 · MERGE",13,mid+" "+bold+` fill="${brass}"`),
  txt(xNext+w/2,246,"6",13,mid+` fill="${muted}"`));
card("shared-5",xMerged,267,tracks[0][5],brass);
card("shared-6",xNext,267,tracks[0][6],brass);
out.push(`<path d="M40 454H1016" stroke="#597185"/>`,
  rect(44,471,12,19,brass,'rx="3"'),
  txt(63,485,"Switch that flips on the next ring.",14),
  txt(1012,485,"The first five states differ; after that, every state agrees.",14,'text-anchor="end"'),
  "</g>","</svg>");
console.log(out.join("\n"));
