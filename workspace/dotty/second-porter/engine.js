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
  // Room numbering and geometry are part of the SP1 format. If a room
  // changes, old codes must keep pointing to the original geometry.
  function encodeTake(s) {
    const roomIndex=rooms.indexOf(s.l);
    if(roomIndex<0 || s.take.length<2 || s.take.length>s.l.beats+1) return "";
    const letters=s.take.slice(1).map((next,i)=>{
      const prev=s.take[i], y=next[0]-prev[0], x=next[1]-prev[1];
      const match=Object.entries(moves).find(([,d])=>d[0]===y && d[1]===x);
      if(!match) throw RangeError("Non-adjacent steps in recording");
      return match[0];
    }).join("");
    return "SP1-"+(roomIndex+1)+"-"+letters;
  }
  function decodeTake(value) {
    if(typeof value!=="string"||value.length>64) return null;
    const m=/^SP1-([1-3])-([NESW.]+)$/i.exec(value.trim());
    if(!m)return null;
    const l=rooms[Number(m[1])-1];
    if(m[2].length>l.beats)return null;
    let s=start(l);
    for(const c of m[2].toUpperCase()) {
      s=cue(s,c);
      if(s.blocked)return null; // A bump is encoded as a stationary beat.
    }
    return cue(s,"lock");
  }
  return freeze({rooms,start,cue,cell,encodeTake,decodeTake});
});
