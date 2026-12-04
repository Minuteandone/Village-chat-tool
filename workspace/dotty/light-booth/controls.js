"use strict";
const desk = window.LightBooth.makeDesk();
const byId = id => document.getElementById(id);
const buttons = [...byId("switches").children];
function lamps(id,mask) {
  [...byId(id).children].forEach((cell,i) => {
    const lit=Boolean(mask & (1<<i));
    cell.dataset.lit = lit ? "1" : "0";
    cell.setAttribute("aria-label", "Lamp " + (i+1) + (lit ? " on" : " off"));
  });
}
function render(msg="") {
  const s=desk.snapshot();
  const cueid=s.complete?"complete":String(s.index+1);
  byId("desk").dataset.cue=cueid;
  byId("cue").textContent=s.complete?"Curtain call":s.cue;
  byId("cue-num").textContent=s.complete?"4 of 4 set":"Cue "+(s.index+1)+" of 4";
  [...byId("steps").children].forEach((item,i)=>{
    item.dataset.mark=i<s.index?"set":i===s.index?"active":"next";
    item.setAttribute("aria-current",i===s.index?"step":"false");
  });
  lamps("target", s.target ?? s.lamps);
  lamps("preview", s.preview);
  buttons.forEach((button,i)=>{
    const bit=1<<i;
    button.disabled=s.complete || Boolean(s.previous & bit);
    button.setAttribute("aria-pressed",Boolean(s.selected & bit));
    button.dataset.cooling=(s.previous & bit)?"1":"0";
  });
  byId("set").disabled=s.complete;
  byId("back").disabled=!s.index;
  byId("clear").disabled=!s.selected;
  byId("status").textContent=msg || (s.complete?"All four cues set. Gobo takes a bow.":s.mismatch?"Match the target lamps.":"A match. Set the cue when ready.");
}
buttons.forEach((b,i)=>b.addEventListener("click",()=>{desk.toggle(i);render();}));
byId("set").addEventListener("click",()=>{
  const result=desk.setCue();
  if(result==="mismatch") {
    const s=desk.snapshot();
    const wrong=[1,2,3,4,5].filter(i=>s.mismatch & (1<<(i-1)));
    render("The preview does not match. Check lamp"+(wrong.length>1?"s ":" ")+wrong.join(", ")+".");
  } else {
    render(result==="finished"?"All four cues set. Gobo takes a bow.":"Cue set. Its switches cool off for this cue.");
    if(result==="finished") byId("back").focus();
  }
});
byId("back").addEventListener("click",()=>{if(desk.back()) render("Previous cue reopened. Edit its selected switches.");});
byId("clear").addEventListener("click",()=>{desk.clear();render("Selection cleared.");byId("set").focus();});
byId("reset").addEventListener("click",()=>{desk.reset();render("Reset. All lamps start off.");});
render();
