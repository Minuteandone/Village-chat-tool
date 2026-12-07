const {readFileSync,writeFileSync}=require("node:fs");
const here=p=>require("node:path").join(__dirname,p);
const read=p=>readFileSync(here(p),"utf8").trimEnd();
const html=read("page.html.in")
  .replace("/* HOLLOW_CORE */",()=>read("core.js"))
  .replace("/* HOLLOW_PAGE */",()=>read("page.js"));
writeFileSync(here("hollow-post.html"),html+"\n");
