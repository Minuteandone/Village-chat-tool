'use strict';
const fs=require('node:fs'),path=require('node:path');
const page=fs.readFileSync(path.join(__dirname,'play.html'),'utf8');
const src=page.match(/<script>([\s\S]*?)<\/script>/)[1];
const {start,fresh,pick,apply,choice,scores,sum,result,startBoard}=new Function(
 src+'\nreturn {start,fresh,pick,apply,choice,scores,sum,result,startBoard};')();

const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a));};
const props=Array.from({length:4},(_,i)=>Array.from({length:4-i-1},(_,j)=>[i,i+1+j])).flat();
let cases=0,valid=0,solved=0;
for(let i=0;i<3;i++)for(let j=i+1;j<3;j++)for(const a of props)for(const b of props){
 const s=fresh(),p=a.map(k=>start[i][k]),q=b.map(k=>start[j][k]);
 p.forEach(n=>eq(pick(s,i,n),true,'pick left'));q.forEach(n=>eq(pick(s,j,n),true,'pick right'));
 eq(pick(s,3-i-j,start[3-i-j][0]),false,'third wheel stayed unchanged');
 const expected=p[0]+p[1]===q[0]+q[1];
 eq(choice(s).legal,expected,'legal prediction');eq(apply(s),expected,'applied');
 cases++;
 if(!expected){eq(s.w,start,'invalid did not mutate');continue;}
 valid++;
 const oracle=s.w.map((a,i)=>{const b=s.w[(i+1)%3];return [...a,...b].sort((m,n)=>m-n).reduce((sum,x,k)=>sum+(a.includes(x)?k:0),0)-6;});
 eq(scores(s.w),oracle,'all tallies');eq(s.w.map(sum),[26,26,26],'equal totals');
 if(result(s).startsWith('Solved')){
   solved++;eq([i,j,p,q,oracle],[1,2,[5,12],[8,9],[9,9,9]],'winning trade');
 }
 eq(apply(s),false,'only one trade');
}
const e=fresh();pick(e,0,1);pick(e,0,4);
eq(pick(e,0,10),false,'third slice');eq(pick(e,0,1),true,'undo tap');eq(e.p[0],[4],'one left');eq(fresh().p,[[],[],[]],'reset clear');
eq([cases,valid,solved],[108,10,1],'all legal, invalid, solved');
console.log('108 candidate pair trades, 10 legal, one solution. All matchup tallies agree with rank sums.');

const mk=()=>({events:{},focuses:0,addEventListener(k,f){this.events[k]=f;},focus(){this.focuses++;}});
const wall=mk(),grid=mk(),status=mk(),trade=mk(),reset=mk();
wall.querySelector=sel=>({focus(){wall.focused=sel;}});
startBoard({getElementById:k=>({wheels:wall,matchups:grid,status,trade,reset})[k]});
eq(trade.disabled,true,'initial trade disabled');
eq((grid.innerHTML.match(/<td /g)||[]).length,48,'three matchup grids');
function checkGrids(wheels){
 const tables=[...grid.innerHTML.matchAll(/<table>([\s\S]*?)<\/table>/g)];
 eq(tables.length,3,'table count');
 for(let i=0;i<3;i++){
  const a=wheels[i],b=wheels[(i+1)%3], html=tables[i][1];
  eq([...html.matchAll(/<th scope="col">(\d+)<\/th>/g)].map(x=>+x[1]),b,'column headers');
  const rows=[...html.matchAll(/<tr><th scope="row">(\d+)<\/th>([\s\S]*?)<\/tr>/g)];
  eq(rows.map(x=>+x[1]),a,'row headers');
  for(let j=0;j<4;j++){
   const cells=[...rows[j][2].matchAll(/aria-label="(Win|Loss)"/g)].map(x=>x[1]);
   eq(cells,b.map(n=>n<a[j]?'Win':'Loss'),'rendered outcomes');
  }
 }
}
checkGrids(start);
const click=(wheel,value)=>wall.events.click({target:{closest:()=>({dataset:{wheel:String(wheel),value:String(value)}})}});
click(1,5);click(1,12);click(2,8);click(2,9);
eq(wall.focused,'[data-wheel="2"][data-value="9"]','keyboard focus stays on selected slice');
eq(trade.disabled,false,'matched pairs enable trade');
trade.events.click();
eq(status.textContent.startsWith('Solved'),true,'ui solved message');
eq((grid.innerHTML.match(/: 9\/16/g)||[]).length,3,'ui shows new matchups');
checkGrids([[1,4,10,11],[2,7,8,9],[3,5,6,12]]);
eq(reset.focuses,1,'focus moved to reset');
reset.events.click();eq(trade.disabled,true,'reset disables trade');
eq((grid.innerHTML.match(/: 7\/16/g)||[]).length,3,'reset restores matchups');
checkGrids(start);
console.log('Simulated controls confirmed focus, 48 rendered outcomes, winning trade, and reset.');
