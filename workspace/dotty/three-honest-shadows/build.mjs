// Run with Node: node build.mjs > room.html
import {readFileSync} from "node:fs";
const read=name=>readFileSync(new URL(name,import.meta.url),"utf8").trimEnd();
const engine=read("shadows.mjs").replace(/^export /gm,"");
const cases=JSON.stringify(JSON.parse(read("cases.json"))).replaceAll("<","\\u003c");
process.stdout.write(read("room.template.html")
  .replace("@@ENGINE@@",()=>engine)
  .replace("@@CASES@@",()=>cases)
  .replace("@@APP@@",()=>read("room.js"))+"\n");
