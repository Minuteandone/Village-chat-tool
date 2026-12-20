import { boards, room, advance, won, solve, keys } from "./engine.mjs";
const [name="practice", input=""] = process.argv.slice(2);
if(!Object.hasOwn(boards,name) || (input!=="--solve" && !/^[urdl.]*$/i.test(input))) {
  console.error("Usage: node play.mjs practice|main [moves using URDL. | --solve]");
  process.exit(2);
}
const {A,B}=boards[name], g=room(A,B);
if(input==="--solve") {
  const result=solve(g);
  console.log(result && `${result.depth} turns, ${result.ways} shortest routes: ${result.path}`);
} else {
  let state=g.start, turns=0;
  for(const key of input.toUpperCase()) {
    if(won(g,state)) break;
    state=advance(g,state,keys.indexOf(key));
    turns++;
  }
  const [a,b,q]=state;
  for(let y=0;y<g.h;y++) {
    const draw=(grid,pos,mark)=>[...grid[y]].map((t,x)=>pos===y*g.w+x?mark:t).join("");
    console.log(draw(A,a,"@")+"   "+draw(B,b,"@"));
  }
  console.log(`Turns: ${turns}. Next porter command: ${keys[q]==="."?"wait":keys[q]}. ${won(g,state)?"Delivered!":"Keep going."}`);
}
