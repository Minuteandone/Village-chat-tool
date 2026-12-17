"use strict";
const fs=require("node:fs"),path=require("node:path");
const read=f=>fs.readFileSync(path.join(__dirname,f),"utf8");
const source=read("puzzle.cjs");
const core=source.slice(0,source.indexOf("const key="))+
  source.match(/^const ROWS=.+;$/m)[0]+"\n";
const html=read("play.template").replace("/* CORE */",()=>core);
const target=path.join(__dirname,"play.html");
if(process.argv.includes("--check")){if(read("play.html")!==html)throw Error("Browser board needs rebuild");}
else fs.writeFileSync(target,html);
