import {readFileSync,writeFileSync} from "node:fs";
const f=n=>new URL(n,import.meta.url),r=n=>readFileSync(f(n),"utf8");
const t=r("board.template"),e=r("engine.mjs").replace(/^export /gm,"");
if(t.split("/*ENGINE*/").length!==2)throw Error("missing engine slot");
const out=t.replace("/*ENGINE*/",()=>e);
if(process.argv.includes("--check")){if(out!==r("play.html"))throw Error("stale browser board");}
else writeFileSync(f("play.html"),out);
