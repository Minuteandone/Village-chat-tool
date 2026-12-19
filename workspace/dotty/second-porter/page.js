(() => {
  "use strict";
  const {rooms,start,cue,cell,encodeTake,decodeTake}=globalThis.SecondPorter;
  const $=id=>document.getElementById(id);
  const room=$("room"), stage=$("stage"), track=$("track"), tiles=$("tiles"), notice=$("notice"),
    ghost=$("ghost"), porter=$("porter"), retry=$("retry"), lock=$("lock"), next=$("next");
  const takeOut=$("takeOut"),takeIn=$("takeIn"),selectTake=$("selectTake");
  const keys={ArrowUp:"N",ArrowLeft:"W",ArrowDown:"S",ArrowRight:"E"," ":"."};
  const buttons={N:$("moveN"),W:$("moveW"),S:$("moveS"),E:$("moveE"),".":$("wait")};
  let s,index,doors;
  const make=(tag,text)=>{const a=document.createElement(tag);a.textContent=text||"";return a;};
  const bool=(id,key,value)=>id.setAttribute(key,String(value));
  const inactive=(el,v)=>bool(el,"aria-disabled",v);
  const message=value=>{notice.textContent=value;};
  const plate=v=>v==="a"||v==="b"?v.toUpperCase():"";
  const describe=([y,x])=>"row "+(y+1)+", column "+(x+1);
  const planned=t=>s.take[Math.min(t,s.take.length-1)];
  function place(node,[y,x]) {
    node.style.left=(100*(x+.5)/s.l.rows[0].length)+"%";
    node.style.top=(100*(y+.5)/s.l.rows.length)+"%";
  }
  function paintTextMap(recording,opened) {
    const same=(at,y,x)=>at[0]===y&&at[1]===x;
    const location=who=>{
      const tile=cell(s.l,who);
      const detail=plate(tile)?" (plate "+plate(tile)+")":
        "AB".includes(tile)?" (shutter "+tile+(tile===opened?", open)":", closed)"):
        tile==="G"?" (delivery)":"";
      return describe(who)+detail;
    };
    $("actor-text").textContent="Ghost: "+location(s.echo)+". "+
      (recording?"Porter: not on the floor yet.":"Porter: "+location(s.porter)+".")+
      (opened?" Open shutter: "+opened+".":" No shutter is open.");
    $("map").textContent=s.l.rows.map((r,y)=>[...r].map((tile,x)=>{
      const e=same(s.echo,y,x), p=!recording&&same(s.porter,y,x);
      const actor=e&&p?"&":e?"E":p?"@":" ";
      return tile+(tile===opened?"+":" ")+actor;
    }).join(" ")).join("\n");
  }
  function repaint() {
    const recording=s.phase==="record", live=s.phase==="deliver";
    $("phase").textContent=recording?"1. Record the ghost":"2. Deliver the parcel";
    $("task").textContent=recording?"Find a plate (a or b) and record when the ghost reaches it. Then lock the recording.":"Before each of your moves, the ghost moves one beat and opens the matching shutter if it stands on a plate.";
    $("counts").textContent=s.beat+" / "+s.l.beats+" beats";
    const opened=recording?"":plate(cell(s.l,s.echo));
    paintTextMap(recording,opened);
    for (const [node,g] of doors) bool(node,"data-open",opened===g);
    stage.setAttribute("data-phase",s.phase);
    bool(stage,"data-with-porter",!recording && s.porter.join()===s.echo.join());
    porter.hidden=recording;
    place(ghost,s.echo);place(porter,s.porter);
    const beats=Array.from({length:s.l.beats},(_,i)=>{
      const t=i+1, b=make("li");b.className="beat";
      const unknown=recording&&t>=s.take.length;
      const p=unknown?"":plate(cell(s.l,planned(t)));
      b.append(make("b",String(t)),make("span",unknown?"?":p||"·"));
      b.setAttribute("aria-label","Beat "+t+": "+(unknown?"not recorded":p?"plate "+p:"no plate"));
      bool(b,"data-plate",!!p);
      if(t===s.beat) b.setAttribute("aria-current","step");
      return b;
    });
    track.replaceChildren(...beats);
    const upcoming=live?plate(cell(s.l,planned(s.beat+1))):"";
    $("nextbeat").textContent=recording?"E is the ghost. In the beat track, ? is not recorded yet.":live?
      "Next beat: "+(upcoming?"shutter "+upcoming+" opens.":"no shutter opens.")+" P is you; E is your ghost.":"P is you; E is your ghost.";
    const canMove=(recording||live)&&s.beat<s.l.beats;
    for(const button of Object.values(buttons)) inactive(button,!canMove);
    inactive(lock,!recording||s.beat===0);
    inactive(retry,recording);
    next.hidden=s.phase!=="won"||index===rooms.length-1;
    takeOut.value=encodeTake(s);
    inactive(selectTake,!takeOut.value);
  }
  function loadRoom(i, take=null) {
    index=i;room.value=String(i);s=take||start(rooms[i]);doors=[];
    stage.style.setProperty("--cols",s.l.rows[0].length);
    track.style.setProperty("--beats",s.l.beats);
    tiles.replaceChildren(...s.l.rows.join("").split("").map(g=>{
      const node=make("div",".#".includes(g)?"":g);
      node.className="tile";node.setAttribute("data-tile",g);
      if(g==="A"||g==="B")doors.push([node,g]);
      return node;
    }));
    repaint();
    message(take?"Ghost loaded in "+s.l.name+". Deliver the parcel to G.":
      "Record your first step. Start: "+describe(s.l.start)+".");
  }
  function act(cmd) {
    const after=cue(s,cmd);
    if(after===s)return;
    s=after;repaint();
    if(cmd==="lock"||cmd==="retry") {
      message("Rewound. The ghost keeps your recording; now carry the parcel to G.");return;
    }
    if(cmd==="reset"){message("Recording erased. Ready for a new take.");return;}
    const open=plate(cell(s.l,s.echo));
    const block=s.blocked?" Blocked by "+(s.blocked==="#"?"a wall":"shutter "+s.blocked)+". The beat still counts.":"";
    if(s.phase==="won") message("Parcel delivered on beat "+s.beat+"!"+(index===rooms.length-1?" All three rooms can be replayed.":""));
    else if(s.phase==="missed") message("Out of beats."+block+" Retry delivery or erase the recording.");
    else if(s.phase==="record") message("Recorded beat "+s.beat+": "+describe(s.echo)+(open?", plate "+open:"")+"."+block);
    else message("Beat "+s.beat+". Porter: "+describe(s.porter)+"; ghost: "+describe(s.echo)+(open?", shutter "+open+" open":"") +"."+block);
  }
  rooms.forEach((l,i)=>{const o=make("option",(i+1)+". "+l.name);o.value=String(i);room.append(o);});
  room.addEventListener("change",()=>loadRoom(Number(room.value)));
  Object.entries(buttons).forEach(([move,b])=>b.addEventListener("click",()=>act(move)));
  lock.addEventListener("click",()=>act("lock"));retry.addEventListener("click",()=>act("retry"));
  $("reset").addEventListener("click",()=>act("reset"));
  next.addEventListener("click",()=>{if(!next.hidden){loadRoom(index+1);room.focus();}});
  selectTake.addEventListener("click",()=>{
    if(!takeOut.value)return;
    takeOut.focus();takeOut.select();
    message("Code selected. Copy it to share this ghost.");
  });
  function openTake() {
    const take=decodeTake(takeIn.value);
    if(!take) { message("That code is invalid. Your current run is unchanged.");return; }
    loadRoom(rooms.indexOf(take.l),take);
    takeIn.value="";
  }
  $("loadTake").addEventListener("click",openTake);
  takeIn.addEventListener("keydown",ev=>{if(ev.key==="Enter"&&!ev.repeat) {ev.preventDefault();openTake();}});
  document.addEventListener("keydown",ev=>{
    if(ev.repeat||ev.altKey||ev.ctrlKey||ev.metaKey||ev.shiftKey||!Object.hasOwn(keys,ev.key))return;
    const target=ev.target?.tagName;
    if(["SELECT","INPUT","TEXTAREA","SUMMARY"].includes(target)||ev.key===" "&&target==="BUTTON")return;
    ev.preventDefault();act(keys[ev.key]);
  });
  loadRoom(0);
})();
