"""Build the impossible-tray challenge with verified route witnesses."""
import argparse
import json
from pathlib import Path
from tray import TARGET, search

HERE=Path(__file__).resolve().parent
CASES=("aBCDE","BCDEA","BACDE","BaCDE","CaBDE","aBCdE")
PAGE="""<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Turn Three: Which Trays Can Be Sorted?</title>
<style>
:root{color-scheme:dark;--ink:#f7ebcf;--brass:#f1c48a}
*{box-sizing:border-box}body{margin:0;background:#192724;color:var(--ink);font:1rem/1.5 system-ui,sans-serif}main{max-width:39rem;margin:auto;padding:clamp(.8rem,4vw,2rem)}
h1{font:normal clamp(2.5rem,8vw,4.2rem)/1.03 Georgia,serif;color:var(--brass);margin:.3em 0}small{color:#bdd5c5;letter-spacing:.14em}p{margin:.65rem 0}
.tilebar{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:.35rem;margin:.8rem 0}
.tile{background:#e9d3a7;color:#263633;border:2px solid #a39a7c;border-radius:.35rem;text-align:center;padding:.35rem .12rem}.tile.back{background:#416157;color:var(--ink);border-color:#789584}
.tile b,.tile span{display:block}.tile b{font:normal clamp(1.55rem,8vw,2.65rem) Georgia,serif}.tile span{font-size:.8rem}
.row{display:flex;flex-wrap:wrap;gap:.5rem;margin:.65rem 0}button{cursor:pointer;font:inherit;color:inherit;background:#304641;border:1px solid #95ae9a;border-radius:.35rem;min-height:48px;padding:.45rem .7rem}
button[aria-disabled=true]{cursor:default;color:#c2cebd;background:#253532}button[aria-pressed=true]{border:2px solid var(--brass)}
:focus-visible{outline:3px solid var(--brass);outline-offset:3px}
#explain{border:1px solid #8c9c85;background:#263633;border-radius:.35rem;padding:.4rem .7rem;margin:.8rem 0}
summary{cursor:pointer}code{overflow-wrap:anywhere;letter-spacing:.1rem;color:var(--brass)}
</style></head>
<body><main>
<header><small>TURN THREE · SIX CASES</small><h1>Can this tray be sorted?</h1>
<p>The goal is A+ B+ C+ D+ E+. Roll left or right, or turn the first three over end for end. A flip reverses those three tiles and changes all three faces.</p>
</header>
<noscript>This challenge needs JavaScript to check your guesses.</noscript>
<div id="app" hidden>
<p id="case" role="status" aria-atomic="true"></p>
<div id="tiles" class="tilebar" aria-hidden="true"></div>
<div class="row" role="group" aria-label="Your guess"><button id="yes" type="button">Can be sorted</button><button id="no" type="button">Impossible</button></div>
<div id="explain" hidden><p id="result" role="status" aria-atomic="true"></p>
<details id="proof"><summary>Why?</summary>
<p id="pairs"></p><p>Rolling five tiles is four adjacent swaps, so it preserves whether the number of out-of-order pairs is odd or even. A flip swaps the outer two of its three tiles and turns all three faces over. That toggles both odd/even counts together. The goal has zero out-of-order pairs and zero backs, so mismatched counts can never reach it.</p>
<p id="route-line"><strong>One route:</strong> <code id="route"></code>. L and R roll; F flips.</p>
</details></div>
<div class="row"><button id="prev" type="button">Previous tray</button><button id="next" type="button">Next tray</button><button id="restart" type="button">Clear guesses</button></div>
</div>
</main>
<script id="cases" type="application/json">__CASES__</script>
<script>
"use strict";
const get=id=>document.getElementById(id),cards=JSON.parse(get("cases").textContent);
const front=c=>c===c.toUpperCase(), say=n=>n%2?"odd":"even";
let current=0,answers=Array(cards.length).fill(null);
function parity(s){
 const letters=s.toUpperCase(), pairs=[];
 for(let i=0;i<s.length;i++)for(let j=i+1;j<s.length;j++)
  if(letters[i]>letters[j])pairs.push(letters[i]+" before "+letters[j]);
 const backs=[...s].filter(c=>!front(c)).length;
 return {pairs,backs,possible:pairs.length%2===backs%2};
}
function render(){
 const {state,route}=cards[current], guess=answers[current], done=guess!==null;
 const read=[...state].map(c=>c.toUpperCase()+" "+(front(c)?"front":"back")).join(", ");
 get("case").textContent="Tray "+(current+1)+" of "+cards.length+": "+read+
    ". Guessed "+answers.filter(x=>x!==null).length+" of "+cards.length+".";
 get("tiles").innerHTML=[...state].map(c=>'<div class="tile'+(front(c)?"":" back")+
   '"><b>'+c.toUpperCase()+'</b><span>'+(front(c)?"front":"back")+'</span></div>').join("");
 get("prev").setAttribute("aria-disabled",String(current===0));
 get("next").setAttribute("aria-disabled",String(current===cards.length-1));
 get("yes").setAttribute("aria-disabled",String(done));
 get("no").setAttribute("aria-disabled",String(done));
 get("yes").setAttribute("aria-pressed",String(guess===true));
 get("no").setAttribute("aria-pressed",String(guess===false));
 get("explain").hidden=!done;
 get("proof").open=false;
 const out=get("result");
 if(!done){
  out.textContent="";get("pairs").textContent="";get("route").textContent="";
  get("route-line").hidden=true;return;
 }
 const {pairs,backs,possible}=parity(state);
 out.textContent=(guess===possible?"Correct. ":"Not quite. ")+(possible?"Can be sorted. ":"Impossible. ")+
  "Out-of-order pairs: "+pairs.length+" ("+say(pairs.length)+"). Backs: "+backs+" ("+say(backs)+").";
 get("pairs").textContent=pairs.length?"Pairs out of order: "+pairs.join("; ")+".":"No pair is out of alphabetical order.";
 get("route-line").hidden=!possible;
 get("route").textContent=(route||"").split("").join(" ");
}
function choose(guess){
 if(answers[current]!==null)return;
 answers[current]=guess;render();
}
function move(delta){const n=current+delta;if(n>=0&&n<cards.length){current=n;render()}}
get("yes").addEventListener("click",()=>choose(true));
get("no").addEventListener("click",()=>choose(false));
get("prev").addEventListener("click",()=>move(-1));
get("next").addEventListener("click",()=>move(1));
get("restart").addEventListener("click",()=>{answers=Array(cards.length).fill(null);current=0;render()});
render();
get("app").hidden=false;
</script></body></html>
"""


def build():
    cards=[dict(state=state,route=search(state)[2].get(TARGET)) for state in CASES]
    assert sum(c["route"] is not None for c in cards)==3
    return PAGE.replace("__CASES__",json.dumps(cards,separators=(",",":")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    out=HERE/"challenge.html"
    data=build().encode()
    if args.check:
        if out.read_bytes()!=data:
            p.exit(1,"Stale Turn Three challenge. Run build_challenge.py.\n")
    else:
        out.write_bytes(data)
