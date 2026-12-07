const fs=require("node:fs"), path=require("node:path");
const here=p=>path.join(__dirname,p);
const read=p=>fs.readFileSync(here(p),"utf8").trimEnd();
const html=read("page.html.in").replace("/* ENGINE */",()=>read("engine.js")).replace("/* PAGE */",()=>read("page.js"));
fs.writeFileSync(here("second-porter.html"),html+"\n");
