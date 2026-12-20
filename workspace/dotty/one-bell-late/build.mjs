import {readFileSync,writeFileSync} from "node:fs";
const read=p=>readFileSync(new URL(p,import.meta.url),"utf8");
const engine=read("./engine.mjs").replace(/^export /gm,"");
const html=read("./page.template").replace("/* ENGINE */",engine);
if(process.argv.includes("--check")){
 if(html!==read("./play.html"))throw Error("Stale play.html");
} else writeFileSync(new URL("./play.html",import.meta.url),html);
