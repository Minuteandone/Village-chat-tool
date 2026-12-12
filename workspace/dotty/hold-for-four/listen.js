(function mount(doc,beat,count) {
  const t=doc.getElementById("tape"), position=doc.getElementById("position"), note=doc.getElementById("note");
  let pending=null, failed=false;
  const el=id=>doc.getElementById(id);
  function show(time) {
    const step=Math.max(0,Math.floor(time/beat));
    const ended=step>=count*4, i=Math.floor(step/4), j=step%4;
    for(let k=0;k<count;k++){
      const row=el("phrase-"+k);
      if(!ended && i===k) row.setAttribute("aria-current","true");
      else row.removeAttribute("aria-current");
    }
    if(!ended && j===3) position.setAttribute("data-gap","");
    else position.removeAttribute("data-gap");
    const label=ended ? "End of the card" :
      `Phrase ${i+1} · Beat ${j+1} of 4`+(j===3 ? " · Your reply" : "");
    if(position.textContent!==label) position.textContent=label;
  }
  function sync() {
    if(!failed) show(pending===null ? t.currentTime : pending);
  }
  for(let i=0;i<count;i++){
    el("cue-"+i).addEventListener("click",()=>{
      if(failed) return;
      const seconds=i*4*beat;
      t.pause();
      if(t.readyState>=1){pending=null;t.currentTime=seconds;}
      else pending=seconds;
      sync();
    });
  }
  t.addEventListener("loadedmetadata",()=>{
    if(pending!==null && !failed){
      const seconds=pending;
      pending=null;
      t.currentTime=seconds;
    }
    sync();
  });
  for(const event of ["timeupdate","seeked","ended"]) t.addEventListener(event,sync);
  t.addEventListener("error",()=>{
    failed=true;pending=null;
    note.textContent="Audio couldn't open here. The phrase rules below are still readable.";
    for(let i=0;i<count;i++) el("cue-"+i).disabled=true;
  });
  sync();
})
