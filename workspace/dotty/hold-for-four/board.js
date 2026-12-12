(function mount(doc, score, names, rules){
  const el = id => doc.getElementById(id);
  let phrase, beat, choice, correct;
  function text(id, value) {
    const item=el(id);
    if(item.textContent!==value) item.textContent=value;
  }
  function render(note="") {
    const done=phrase===score.length;
    if(done){
      text("title","Rehearsal complete");
      text("rule","Six phrases are in the book.");
    } else {
      text("title",`Phrase ${phrase+1} of ${score.length}`);
      text("rule",rules[score[phrase][1]]);
    }
    for(let i=1;i<=4;i++){
      if(!done && beat===i) el("beat"+i).setAttribute("aria-current","step");
      else el("beat"+i).removeAttribute("aria-current");
      text("cue"+i,done ? "—" : i===4 ? (choice ? names[choice] : beat===4 ? "Waiting" : "Reply") :
        beat>=i ? names[score[phrase][0][i-1]] : "—");
    }
    text("next",done ? "Next beat" : choice ?
      (phrase===score.length-1 ? "Finish card" : "Next phrase") : "Next beat");
    if(done) {
      text("report",`Rehearsal complete. ${correct}/${score.length} cues matched.`);
      return;
    }
    const [cues,rule]=score[phrase];
    const heard=Array.from(cues.slice(0,beat),c=>names[c]).join(", ");
    const prefix=`Phrase ${phrase+1}. Beat ${beat} of 4. ${rules[rule]} Heard: ${heard}.`;
    let detail="Step one beat when ready.";
    if(beat===4) detail="Beat 4 is holding. Send Bell or Knock.";
    if(choice) {
      const needed=rule==="repeat" ? 2 : 1;
      const target=Object.keys(names).find(c=>Array.from(cues).filter(mark=>mark===c).length===needed);
      detail=`You sent ${names[choice]}. ${choice===target ? "Matched." : "Not this time."} ${names[target]} appeared ${needed} ${needed===1 ? "time" : "times"}.`;
    }
    text("report",[prefix,note,detail].filter(Boolean).join(" "));
  }
  function reset(){
    phrase=0; beat=1; choice=""; correct=0; render();
  }
  function tap(command){
    if(command==="reset") return reset();
    if(phrase===score.length) return;
    if(command==="next"){
      if(choice){phrase++; beat=1; choice=""; return render();}
      if(beat===4) return render("Choose Bell or Knock before starting the next phrase.");
      beat++;
      return render();
    }
    if(beat<4) return render("Too soon; no choice counted.");
    if(choice) return render("That phrase already has a reply.");
    choice=command==="bell" ? "B" : "K";
    const [cues,rule]=score[phrase];
    const matches=Array.from(cues).filter(c=>c===choice).length;
    correct+=Number(matches===(rule==="repeat" ? 2 : 1));
    render();
  }
  for(const id of ["next","bell","knock","reset"]){
    el(id).addEventListener("click",()=>tap(id));
    el(id).addEventListener("keydown",e=>{
      if(e.repeat && (e.key==="Enter" || e.key===" ")) e.preventDefault();
    });
  }
  reset();
})
