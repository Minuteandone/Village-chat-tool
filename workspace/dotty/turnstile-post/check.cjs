'use strict';
const assert=require('node:assert/strict');
const {ROWS,GAME,PRACTICE_ROWS,PRACTICE_GAME,solve,session,board}=require('./post.cjs');

// Independent model keeps the current floor as text, and sorted letters.
// The coordinate key includes the full mutable floor, never the bitmask.
function alternate(rows,modelGame){
  const init=rows.join('');
  const w=rows[0].length,h=rows.length;
  const source=init.indexOf('S');
  const key=(at,floor,letters)=>[at,floor,letters].join('/');
  const initial=key(source,init,'');
  const frontier=[[initial,1,'']];
  const visited=new Set([initial]);
  let moves=0,links=0,answer=null;
  while(frontier.length){
    const later=new Map();
    for(const [k,multiplicity,path] of frontier){
      let [at,floor,letters]=k.split('/');at=Number(at);
      if(floor[at]==='E'&&letters==='abc'){
        if(!answer)answer={distance:moves,ways:0,path};
        if(answer.distance===moves)answer.ways+=multiplicity;
        continue;
      }
      const flips=[...modelGame.gates].reduce((n,[i,bit])=>floor[i]===init[i]?n:n|bit,0);
      const mail=[...'abc'].reduce((n,ch,i)=>letters.includes(ch)?n|1<<i:n,0);
      const model={pos:at,flips,mail}, outcomes={};
      const options={N:at-w,E:at+1,S:at+w,W:at-1};
      if(at%w===0)delete options.W;
      if(at%w===w-1)delete options.E;
      for(const [dir,next] of Object.entries(options)){
        if(next<0||next>=w*h||floor[next]==='#')continue;
        if((floor[at]==='|'&&/[EW]/.test(dir))||(floor[at]==='-'&&/[NS]/.test(dir)))continue;
        links++;
        const changed=/[-|]/.test(floor[at])?floor.slice(0,at)+(floor[at]==='-'?'|':'-')+floor.slice(at+1):floor;
        const collected=/[abc]/.test(floor[next])?[...new Set(letters+floor[next])].sort().join(''):letters;
        const dest=key(next,changed,collected);
        outcomes[dir]=dest;
        if(visited.has(dest))continue;
        if(later.has(dest))later.get(dest)[1]+=multiplicity;
        else later.set(dest,[dest,multiplicity,path+dir]);
      }
      for(const [index,dir] of [...'NESW'].entries()){
        const result=modelGame.step(model,index);
        if(!result){assert.equal(outcomes[dir],undefined);continue;}
        const chars=[...init];for(const [i,bit] of modelGame.gates)if(result.flips&bit)chars[i]=chars[i]==='-'?'|':'-';
        const held=[...'abc'].filter((_,i)=>result.mail&(1<<i)).join('');
        assert.equal(key(result.pos,chars.join(''),held),outcomes[dir]);
      }
    }
    frontier.splice(0,frontier.length,...later.values());
    for(const [k] of frontier)visited.add(k);
    moves++;
  }
  return {...(answer??{distance:null,ways:0,path:null}),states:visited.size,links};
}
const expected={"distance":26,"ways":1,"path":"SESWWWEENNNNWSNWWSSNNEESEN","states":2015,"links":3960};
assert.deepEqual(solve(GAME),expected);
assert.deepEqual(alternate(ROWS,GAME),expected);
const practiceExpected={distance:9,ways:1,path:'SSSNEEEWW',states:54,links:89};
assert.deepEqual(solve(PRACTICE_GAME),practiceExpected);
assert.deepEqual(alternate(PRACTICE_ROWS,PRACTICE_GAME),practiceExpected);
const lesson=session(PRACTICE_GAME), main=session();
main.apply('S');
const parked=main.state();
for(const c of practiceExpected.path)assert.equal(lesson.apply(c),true);
assert.equal(PRACTICE_GAME.goal(lesson.state()),true);
lesson.apply('u');
assert.equal(PRACTICE_GAME.goal(lesson.state()),false);
lesson.apply('r');
assert.equal(lesson.moves(),0);
assert.deepEqual(main.state(),parked);
assert.equal(main.moves(),1);

// Entering sideways is allowed, but a wrong-axis departure is not.
// Undo of a legal departure restores both position and old gate orientation.
const simple=board(['.abc','S|E.','....']);
const entered=simple.step(simple.start,1);
assert.equal(simple.step(entered,1),null);
const left=simple.step(entered,0);
assert.ok(left.flips);
const back=simple.step(left,2);
assert.ok(simple.step(back,1));
assert.equal(simple.step(back,0),null);
const p=session();
assert.equal(p.apply('n'),true);
assert.equal(p.apply('u'),true);
assert.deepEqual(p.state(),GAME.start);
for(const c of expected.path)assert.equal(p.apply(c),true);
assert.equal(p.moves(),26);
assert.equal(GAME.goal(p.state()),true);
assert.equal(p.apply('n'),false);
p.apply('u');
assert.equal(GAME.goal(p.state()),false);
p.apply('r');
assert.deepEqual(p.state(),GAME.start);
assert.equal(p.moves(),0);
console.log('Two independent solvers agree on 2,015 states, 3,960 moves and a unique shortest 26-move delivery. The nine-move practice route matches across 54 states and 89 moves. Departure, undo, reset and independent rooms passed.');
