'use strict';
const DELTAS=[[-1,0],[0,1],[1,0],[0,-1]], DIRS='NESW';
function board(rows){
  const h=rows.length,w=rows[0].length,cells=rows.join('');
  const gates=new Map(), letters='abc', count=(s)=>cells.split(s).length-1;
  if (!rows.every(r=>r.length===w)||/[^.#SabcE|\-]/.test(cells)||[...'SabcE'].some(c=>count(c)!==1)) throw Error('Invalid map');
  [...cells].forEach((c,i)=>{if(c==='|'||c==='-')gates.set(i,1<<gates.size)});
  if(gates.size>16)throw Error('Too many turnstiles');
  const bits=gates.size;
  const code=({pos,flips,mail})=>((pos*8+mail)<<bits)|flips;
  const start={pos:cells.indexOf('S'),flips:0,mail:0};
  const goal=s=>cells[s.pos]==='E'&&s.mail===7;
  function step(s,d){
    if(goal(s)||d<0||d>=4)return null;
    const [dy,dx]=DELTAS[d],y=Math.floor(s.pos/w)+dy,x=s.pos%w+dx;
    if(x<0||x>=w||y<0||y>=h)return null;
    const at=y*w+x, tile=cells[at], gate=gates.get(s.pos)||0, horizontal=(cells[s.pos]==='-')!==Boolean(s.flips&gate);
    if(tile==='#'||(gate&&horizontal!==Boolean(d&1)))return null;
    const k=letters.indexOf(tile);
    return {pos:at,flips:s.flips^gate,mail:s.mail|(k===-1?0:1<<k)};
  }
  function draw(s){
    return rows.map((row,y)=>[...row].map((c,x)=>{const z=y*w+x, g=gates.get(z);
      if(z===s.pos)return '@'; if(g&&(s.flips&g))return c==='|'?'-':'|';
      return letters.includes(c)&&(s.mail&(1<<letters.indexOf(c)))?'.':c;
    }).join('')).join('\n');
  }
  return {start,step,code,goal,draw,gates};
}
function solve(b){
  const nodes=[{s:b.start,dist:0,ways:1,path:''}],byKey=new Map([[b.code(b.start),nodes[0]]]);
  let best=null,ways=0,links=0;
  for(let i=0;i<nodes.length;i++){
    const n=nodes[i];
    if(b.goal(n.s)){if(!best)best=n;if(n.dist===best.dist)ways+=n.ways;}
    for(let d=0;d<4;d++){
      const s=b.step(n.s,d);if(!s)continue;
      links++; const k=b.code(s),old=byKey.get(k);
      if(!old){const v={s,dist:n.dist+1,ways:n.ways,path:n.path+DIRS[d]};byKey.set(k,v);nodes.push(v);}
      else if(old.dist===n.dist+1)old.ways+=n.ways;
    }
  }
  return {distance:best?.dist??null,ways,path:best?.path??null,states:nodes.length,links};
}

const ROWS=["..|E.",".#|.#","c#.S-",".##-|","#ab.."];
const GAME=board(ROWS);
const PRACTICE_ROWS=['S..#','.##.','|Eca','b##.'];
const PRACTICE_GAME=board(PRACTICE_ROWS);
function session(game=GAME){
  const history=[game.start];
  function apply(key){
    if(key==='u'){if(history.length>1)history.pop();return true;}
    if(key==='r'){history.length=1;return true;}
    if(key.length!==1||!DIRS.includes(key.toUpperCase()))return false;
    const next=game.step(history.at(-1),DIRS.indexOf(key.toUpperCase()));
    if(!next)return false;history.push(next);return true;
  }
  return {apply,state:()=>history.at(-1),moves:()=>history.length-1};
}
if(require.main===module){
  if(process.argv.includes('--audit')) console.log(JSON.stringify(solve(GAME),null,2));
  else{
    const play=session();
    function show(){
      const s=play.state(), position=ROWS.join('')[s.pos],gate=GAME.gates.get(s.pos)||0;
      console.log(GAME.draw(s));
      if(gate)console.log('Underfoot: '+(((position==='-')!==Boolean(s.flips&gate))?'horizontal':'vertical')+' turnstile.');
      console.log(`Moves: ${play.moves()} | Letters: ${['a','b','c'].filter((_,i)=>s.mail&(1<<i)).join(' ')||'none'}`);
      if(GAME.goal(s))console.log('Delivered. Undo or reset to play again.');
    }
    console.log('TURNSTILE POST\nCollect a, b and c, then reach E. The stripe underfoot limits your exit; leaving flips it.\nType n/e/s/w (or a route), u to undo, r to reset, q to quit.');
    show();
    const rl=require('node:readline').createInterface({input:process.stdin,output:process.stdout,terminal:process.stdin.isTTY});
    rl.on('line',line=>{
      const input=line.trim().toLowerCase();
      if(input==='q'){rl.close();return;}
      if(!input)return;
      for(const key of input){if(!play.apply(key)){console.log('No move: '+key);break;}}
      show();
    });
  }
}
module.exports={board,solve,ROWS,GAME,PRACTICE_ROWS,PRACTICE_GAME,session};
