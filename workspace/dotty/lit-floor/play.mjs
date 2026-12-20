import {directions,levels,move,room,solve} from "./engine.mjs";
const [name="practice",input=""]=process.argv.slice(2);
if(!Object.hasOwn(levels,name)||(input!=="--solve"&&!/^[URDL]*$/i.test(input))){
  console.error("Usage: node play.mjs practice|main [URDL sequence or --solve]");
  process.exit(2);
}
const {tiles,start,exit}=levels[name],g=room(tiles,start,exit);
if(input==="--solve"){
  const s=solve(g);
  console.log(`${s.d} moves, ${s.ways} shortest routes: ${s.path}`);
}else{
  let s=g.start,moves=0;
  for(const ch of input.toUpperCase()){
    if(s[0]===exit)break;
    const t=move(g,s,directions.indexOf(ch));
    if(!t){console.log("Blocked at "+ch+"; no move spent.");break;}
    s=t;moves++;
  }
  const [pos,lights]=s, lit=i=>(lights&(1<<i))!==0;
  for(let y=0;y<g.n;y++)console.log(Array.from({length:g.n},(_,x)=>{
    const i=y*g.n+x;
    return i===pos?"@":i===exit?"X":lit(i)?"+":".";
  }).join(" "));
  console.log(`Moves: ${moves}. ${pos===exit?"Exit reached.":"Exit light "+(lit(exit)?"on.":"off.")}`);
}
