import {readFileSync} from "node:fs";
const read=name=>readFileSync(new URL(name,import.meta.url),"utf8");
const book=read("stair-that-waits.md");
const groups=[...book.matchAll(/^## ([^\n]+)\n([\s\S]*?)(?=^## |$(?![\s\S]))/gm)];
const escape=s=>s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const inline=s=>escape(s).replace(/\*([^*]+)\*/g,"<em>$1</em>")
  .replace(/\[([^\]]+)\]\(#([a-z-]+)\)/g,'<a href="#$2">$1</a>');
const pages=groups.map(([,name,body])=>{
  const id=name.toLowerCase().replaceAll(" ","-");
  const blocks=body.trim().split(/\n\n+/).map(block=>block.startsWith("- ")
    ? "<ul>"+block.split("\n").map(l=>"<li>"+inline(l.slice(2))+"</li>").join("")+"</ul>"
    : "<p>"+inline(block.replaceAll("\n"," "))+"</p>");
  return '<section class="scene" id="'+id+'">\n<h2 tabindex="-1">'+escape(name)+"</h2>\n"+blocks.join("\n")+"\n</section>";
});
process.stdout.write(read("stair-page.template.html").replace("@@SCENES@@",()=>pages.join("\n")));
