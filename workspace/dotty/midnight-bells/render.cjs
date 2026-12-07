"use strict";
const fs=require("node:fs"), path=require("node:path"), assert=require("node:assert/strict");
const read=f=>fs.readFileSync(path.join(__dirname,f),"utf8");
const rows=[...read("README.md").matchAll(/^\| ([A-G]) \| ([A-G]) \| ([A-G]) \|$/gm)];
assert.equal(rows.map(r=>r[1]).join(""),"ABCDEFG");
const template=read("board-template.html");
assert.ok(template.includes("/* CORDS */"));
process.stdout.write(template.replace("/* CORDS */",JSON.stringify(rows.map(r=>r.slice(2)))));
