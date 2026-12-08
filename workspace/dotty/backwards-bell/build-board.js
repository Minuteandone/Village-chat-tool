"use strict";
const fs=require("node:fs");
const path=require("node:path");
const content=name=>fs.readFileSync(path.join(__dirname,name),"utf8");
const html=content("board.template.html").replace("<!-- ENGINE -->",()=>content("bell.js").trimEnd());
if(process.argv.includes("--check")) {
  if(html!==content("backwards-bell.html")) throw new Error("Board does not match source. Run node build-board.js.");
} else fs.writeFileSync(path.join(__dirname,"backwards-bell.html"),html);
