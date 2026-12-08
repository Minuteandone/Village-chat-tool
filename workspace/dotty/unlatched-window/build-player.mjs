// Node, no packages: node build-player.mjs > listen.html
import {readFileSync} from "node:fs";
const read=name=>readFileSync(new URL(name,import.meta.url));
const template=read("listen.template.html").toString("utf8");
process.stdout.write(template.replace("@@LATCHED@@",()=>read("latched.mp3").toString("base64"))
  .replace("@@OPEN@@",()=>read("open.mp3").toString("base64")));
