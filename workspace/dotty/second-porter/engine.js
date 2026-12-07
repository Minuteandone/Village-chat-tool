/* The Second Porter: deterministic recording and replay. No UI or clock. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.SecondPorter = factory();
})(globalThis, function () {
  "use strict";
  const moves=Object.freeze({N:Object.freeze([-1,0]), E:Object.freeze([0,1]), S:Object.freeze([1,0]),
    W:Object.freeze([0,-1]), ".":Object.freeze([0,0])});
  function room(name,beats,rows) {
    let start, goal;
    rows.forEach((row,y)=>[...row].forEach((tile,x)=>{
      if(tile==="P") start=Object.freeze([y,x]);
      if(tile==="G") goal=Object.freeze([y,x]);
    }));
    return Object.freeze({name,beats,rows:Object.freeze(rows),start,goal});
  }
  const rooms=Object.freeze([
    room("First delivery",4,["#######","#..a###","#P..AG#","#######"]),
    room("Two shutters",7,["#########","#..a.b###","#.#######","#P..A.BG#","#########"]),
    room("The return bell",11,["###########","#..a..b####","#.#########","#P..A.B.AG#","###########"]),
  ]);
  const cell=(l,[y,x])=>l.rows[y]?.[x]||"#";
  const gate=t=>t==="A"||t==="B";
  const freeze=Object.freeze;
  function step(l, at, move, pressed) {
    if (!Object.hasOwn(moves,move)) throw RangeError("Unknown move: "+move);
    const [dy,dx]=moves[move], next=freeze([at[0]+dy,at[1]+dx]), tile=cell(l,next);
    // A shutter can close behind or around the porter. Only entering it is blocked.
    const blocked=move!=="." && (tile==="#"||(gate(tile)&&tile.toLowerCase()!==pressed));
    return freeze({at:blocked?at:next,blocked:blocked?tile:null});
  }
  function start(l) {
    return freeze({l,take:freeze([l.start]),phase:"record",beat:0,porter:l.start,echo:l.start,blocked:null});
  }
  function cue(s, cmd) {
    if(cmd==="reset") return start(s.l);
    if(cmd==="lock") {
      if(s.phase!=="record"||s.take.length<2) return s;
      return freeze({...s,phase:"deliver",beat:0,porter:s.l.start,echo:s.l.start,blocked:null});
    }
    if(cmd==="retry") {
      if(s.phase==="record") return s;
      return freeze({...s,phase:"deliver",beat:0,porter:s.l.start,echo:s.l.start,blocked:null});
    }
    if(!Object.hasOwn(moves,cmd)) throw RangeError("Unknown command: "+cmd);
    if(s.beat>=s.l.beats||s.phase==="won"||s.phase==="missed") return s;
    const beat=s.beat+1;
    if(s.phase==="record") {
      const {at,blocked}=step(s.l,s.echo,cmd,null);
      return freeze({...s,beat,echo:at,blocked,take:freeze([...s.take,at])});
    }
    const echo=s.take[Math.min(beat,s.take.length-1)];
    const {at,blocked}=step(s.l,s.porter,cmd,cell(s.l,echo));
    const phase=cell(s.l,at)==="G"?"won":beat===s.l.beats?"missed":"deliver";
    return freeze({...s,phase,beat,echo,porter:at,blocked});
  }
  return freeze({rooms,start,cue,cell});
});
