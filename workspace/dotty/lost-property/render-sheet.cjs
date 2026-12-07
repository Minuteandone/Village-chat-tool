"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname,"README.md"),"utf8");
const slips = [...source.matchAll(/^(\d+)\. (.+)\.$/gm)].map(([,n,s])=>[Number(n),s+"."]);
assert.deepEqual(slips.map(([n])=>n),[1,2,3,4,5,6,7]);
const ink="#272d32", muted="#635f57", rule="#a49c89", paper="#f4f1e8", accent="#856044";
const esc = s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;");
const text=(x,y,s,px=11,more="")=>`<text x="${x}" y="${y}" font-size="${px}" ${more}>${esc(s)}</text>`;
const line=(a,b,c,d,color=rule)=>`<path d="M ${a},${b} L ${c},${d}" fill="none" stroke="${color}" stroke-width=".75"/>`;
const box=(x,y,w,h,fill="none",stroke=rule,r=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width=".75"/>`;
const bold='font-weight="700"', mid='text-anchor="middle"', small='letter-spacing="1.35"';
const a=[
  '<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" viewBox="0 0 612 792" role="img" aria-labelledby="title desc">',
  '<title id="title">Lost Property at Closing: pencil sheet</title>',
  '<desc id="desc">Five empty drawers, seven clue slips and an optional table for solving. The complete text puzzle is also in the README.</desc>',
  box(0,0,612,792,"#fff","none"),
  `<g fill="${ink}" font-family="DejaVu Sans, sans-serif">`,
  text(43,52,"LOST PROPERTY DESK   /   END OF SHIFT",10,small),
  text(43,92,"Lost Property at Closing",33,'font-family="DejaVu Serif, serif" font-weight="700"'),
  text(43,119,"One object per drawer. Exactly one slip is wrong.",12,bold),
  text(43,139,"Write the five objects in their drawers and identify the wrong slip.",11),
  line(43,157,569,157),
  text(43,184,"01   Cabinet",16,bold),
  text(569,182,"LEFT TO RIGHT",9,small+' text-anchor="end"'),
  box(43,198,526,70,paper,accent,4),
];
for(let i=0;i<5;i++){
  const x=50+i*104, n=i+1;
  a.push(`<g id="drawer-${n}">`,box(x,204,96,58,"#fff",accent,4),
    box(x+37,208,22,15,paper,rule,3), text(x+48,219,n,9,mid+" "+bold),
    line(x+10,252,x+86,252),"</g>");
}
a.push(text(43,297,"02   Seven slips",16,bold),
  text(43,316,"“Left of” allows a gap unless the slip says “immediately.”",10));
for(const [n,clue] of slips){
  const y=327+(n-1)*24;
  a.push(`<g id="slip-${n}">`,box(43,y,526,22,n%2?paper:"#fff","none",2),
    text(61,y+15,n,10,mid+" "+bold),text(83,y+15,clue,11),"</g>");
}
a.push(line(43,507,569,507),text(43,538,"03   Working space",16,bold),
  text(43,557,"Cross out impossible drawers, or jot down what the slips imply.",10),
  box(43,568,281,155,"#fff",rule),text(55,585,"Object",9,bold));
const things=["Bell","Compass","Key","Shell","Spool"];
for(let c=0;c<=5;c++){
  const x=134+c*38;
  a.push(line(x,568,x,723));
  if(c<5) a.push(text(x+19,585,c+1,9,mid+" "+bold));
}
for(const [i,thing] of things.entries()){
  const y=593+i*26;
  a.push(line(43,y,324,y),text(55,y+17,thing,10));
}
a.push(text(349,585,"Wrong slip:",11,bold),line(425,585,451,585,ink),
  text(349,612,"Notes",10,bold));
for(let i=0;i<4;i++) a.push(line(349,633+30*i,569,633+30*i));
a.push(text(43,752,"PENCIL EDITION   /   FILE AFTER CLOSING",9,small+` fill="${muted}"`),"</g>","</svg>");
console.log(a.join("\n"));
