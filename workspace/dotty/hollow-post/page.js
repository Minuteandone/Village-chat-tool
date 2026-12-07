(() => {
  "use strict";
  const {levels,start,act} = globalThis.HollowPost;
  const byId = id => document.getElementById(id);
  const room=byId("room"), heading=byId("mapname"), map=byId("map"),
    stations=byId("stations"), sockets=byId("sockets"), echoes=byId("echoes"),
    budget=byId("budget"), notice=byId("notice"), guess=byId("guess"), next=byId("next");
  let number, state, marks, cells, controls, selector;
  const plural=(n,word)=>n===1?word:word+"s";
  const make=(tag,txt)=>{const e=document.createElement(tag); e.textContent=txt || ""; return e;};
  function button(text,action) {
    const b=make("button",text);
    b.type="button";
    b.addEventListener("click",action);
    return b;
  }
  function status(message) {notice.textContent=message;}
  function render() {
    const {left,heard,result}=state;
    budget.textContent=left+" new "+plural(left,"ping")+" left";
    const rows=heard.length ? heard.map(h=>make("li",h.station+": "+h.steps.join(" and ")+" steps"))
      : [make("li","No echoes yet")];
    echoes.replaceChildren(...rows);
    for (const [tag,b] of controls) {
      const done=heard.some(h=>h.station===tag);
      b.textContent=done?"Replay "+tag:"Ping "+tag;
      b.setAttribute("aria-disabled",String(!!result || !left && !done));
    }
    for (const [tag,b] of selector) {
      b.setAttribute("aria-pressed",String(marks.has(tag)));
      b.setAttribute("aria-disabled",String(!!result));
      cells.get(tag).setAttribute("data-mark",marks.has(tag)?"yes":"no");
    }
    guess.setAttribute("aria-disabled",String(!!result));
    next.hidden=result!=="found" || number+1>=levels.length;
  }
  function listening(tag) {
    if (state.result) {status("Reset or choose another room to keep playing.");return;}
    const newPing=!state.heard.some(h=>h.station===tag);
    const data = act(state,"ping",tag);
    state=data.state; render();
    status(data.message+(newPing&&state.heard.at(-1)?.station===tag?" "+budget.textContent+".":""));
  }
  function mark(tag) {
    if (state.result) return;
    if (marks.has(tag)) marks.delete(tag);
    else if (marks.size < 2) marks.add(tag);
    else {status("Clear one marked socket before adding another.");return;}
    render();
    status(marks.size ? "Marked sockets: "+[...marks].sort().join(" and ")+".":"No sockets marked.");
  }
  function open(index, message) {
    number=index; const level=levels[index];
    room.value=String(index);
    state=start(level); marks=new Set(); cells=new Map();
    controls=new Map(); selector=new Map();
    heading.textContent=(index+1)+". "+level.name;
    map.replaceChildren(...level.rows.map((line,y)=>{
      const row=make("tr");
      [...line].forEach((tag,x)=>{
        const td=make("td"), glyph=make("span",tag==="#"?"×":tag==="."?"·":tag), description=make("span");
        const kind=tag==="#"?"wall":tag==="."?"floor":level.probes.includes(tag)?"station":"socket";
        const labelled=kind==="station"||kind==="socket";
        glyph.setAttribute("aria-hidden","true"); description.className="sr";
        description.textContent="Row "+(y+1)+", column "+(x+1)+": "+kind+(labelled?" "+tag:"");
        td.setAttribute("data-kind",kind); td.append(glyph,description);row.append(td);
        if(labelled) cells.set(tag,td);
      });
      return row;
    }));
    for (const p of level.probes) controls.set(p,button("Ping "+p,()=>listening(p)));
    for (const s of level.sockets) {
      const b=button(s,()=>mark(s));b.setAttribute("aria-label","Socket "+s); selector.set(s,b);
    }
    stations.replaceChildren(...controls.values());
    sockets.replaceChildren(...selector.values());
    render(); status(message);
  }
  levels.forEach((l,i)=>{const o=make("option",(i+1)+". "+l.name);o.value=String(i);room.append(o);});
  room.addEventListener("change",()=>open(Number(room.value),"New room. "+levels[Number(room.value)].name+"."));
  guess.addEventListener("click",()=>{
    if(state.result) return;
    if(marks.size!==2) {status("Mark exactly two different socket numbers first.");return;}
    const data=act(state,"guess",[...marks].join(""));
    state=data.state; render();
    status(state.result==="found"&&number===levels.length-1?data.message+" Last room cleared.":data.message);
  });
  byId("reset").addEventListener("click",()=>open(number,"Room reset. "+levels[number].budget+" pings available."));
  next.addEventListener("click",()=>{
    if(next.hidden) return;
    open(number+1,"Next room. "+levels[number+1].name+"."); heading.focus();
  });
  open(0,"Choose a station when you’re ready.");
})();
