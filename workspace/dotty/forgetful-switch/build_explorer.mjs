import fs from "node:fs";
import {H, words, train, step, logit} from "./train.mjs";

const corpus=[1,2,3,4].flatMap(words);
const models=[2,8].map(seed=>({seed,weights:train(seed,corpus)}));
const report=JSON.parse(fs.readFileSync(new URL("audit.json",import.meta.url),"utf8"));
for(const {seed,weights} of models){
  const known=report.find(x=>x.seed===seed);
  for(const bits of ["10100","00100"]){
    let h=Array(H).fill(0);
    for(const [i,d] of [...bits].entries()){
      h=step(weights,h,Number(d));
      if(Math.abs(logit(weights,h)-known["trace"+bits][i].score)>1e-9)throw Error("trained model no longer matches audit");
    }
  }
}
const template=fs.readFileSync(new URL("explore.template",import.meta.url),"utf8");
if(template.split("@@MODELS@@").length!==2)throw Error("model placeholder changed");
const html=template.replace("@@MODELS@@",JSON.stringify(models));
const target=new URL("explore.html",import.meta.url);
if(process.argv.includes("--check")){
  if(fs.readFileSync(target,"utf8")!==html)throw Error("explorer is stale");
  console.log("Switch explorer rebuilt exactly.");
}else{fs.writeFileSync(target,html);}
