"use strict";
const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm"), path=require("node:path");
const {execFileSync}=require("node:child_process");
const html=fs.readFileSync(path.join(__dirname,"catalog.html"),"utf8");
const fixture=JSON.parse(execFileSync(process.argv[2] || "python3",["-B","-c",String.raw`
import itertools,json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote
from find_pages import catalog,fold,select
pages=catalog()
class Scan(HTMLParser):
    rows=[]
    link=[]
    features=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="li":
            self.rows.append(a)
        if tag=="a":
            self.link.append(a["href"])
        if tag=="input" and a.get("type")=="checkbox":
            self.features.append(a["value"])
scan=Scan()
scan.feed(Path("catalog.html").read_text(encoding="utf-8"))
assert len(scan.rows)==len(scan.link)==len(pages)
for i,(r,url,p) in enumerate(zip(scan.rows,scan.link,pages)):
    assert r["data-path"]==p.path
    assert int(r["data-order"])==i
    assert int(r["data-bytes"])==p.size_bytes
    assert r["data-features"].split()==list(p.features)
    assert r["data-key"]==fold(" ".join((p.title,p.path,p.description)))
    assert url=="https://github.com/Minuteandone/Village-chat-tool/blob/main/workspace/dotty/"+quote(p.path,safe="/")
fixtures=[]
for words,cap,tags in itertools.product(["","blank","FERRY","sound","no-such-page","wet corners"],[None,25,100,150,250],[[],*([f] for f in scan.features),["audio","controls"],["controls","svg"]]):
    chosen=select(pages,words.split(),tags,cap)
    fixtures.append([words,cap,tags,[r.path for r in chosen], [r.path for r in sorted(chosen,key=lambda p:(p.size_bytes,pages.index(p)))]])
print(json.dumps({"rows":scan.rows,"features":scan.features,"fixtures":fixtures}))
`],{cwd:__dirname,encoding:"utf8",maxBuffer:4*1024*1024}));
const el=v=>({value:v, checked:false, textContent:"", events:{}, addEventListener(k,f){this.events[k]=f}});
const buttons=fixture.features.map(el);
const form=el("");
form.querySelectorAll=()=>buttons;
const orig=fixture.rows.map(row=>({dataset:Object.fromEntries(Object.entries(row).map(([k,v])=>[k.slice(5),v])), hidden:false}));
const list={children:[...orig],dataset:{},append(node){this.children.splice(this.children.indexOf(node),1);this.children.push(node)}};
const q=el(""), size=el(""), sort=el("title"), count=el("");
const els={filters:form,results:list,q,size,sort,count};
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],{
  document:{getElementById:k=>els[k]}
});
const visible=()=>list.children.filter(x=>!x.hidden).map(x=>x.dataset.path);
let cases=0;
for(const [words,limit,tags,titles,sizes] of fixture.fixtures){
  q.value=words;size.value=limit==null?"":String(limit);
  for(const b of buttons)b.checked=tags.includes(b.value);
  for(const [mode,expected] of [["title",titles],["size",sizes]]){
    sort.value=mode;form.events.input();
    assert.deepEqual(visible(),expected);
    assert.equal(count.textContent,expected.length===0?"No matching pages":expected.length===1?"1 page":expected.length+" pages");
    cases++;
  }
}
q.value="no-such-page";size.value="25";sort.value="size";buttons[0].checked=true;
form.events.input();
assert.equal(visible().length,0);
let prevented=false;form.events.reset({preventDefault(){prevented=true}});
assert(prevented);
assert.equal(q.value,"");assert.equal(size.value,"");assert.equal(sort.value,"title");
assert(buttons.every(b=>!b.checked));
assert.deepEqual(visible(),orig.map(r=>r.dataset.path));
let cancelled=false;form.events.submit({preventDefault(){cancelled=true}});
assert(cancelled);
console.log(fixture.rows.length+" paths, titles/keys, byte counts, tags and GitHub links matched; "+cases+" browser/CLI filter and sort cases passed.");
