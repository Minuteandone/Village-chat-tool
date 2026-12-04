const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname, "roll-it-back.html"), "utf8");
const js = html.match(/<script>([\s\S]+)<\/script>/)[1];
const fields = new Map();
for (const [,id] of html.matchAll(/\bid="([\w-]+)"/g)) {
  assert(!fields.has(id), "duplicate ID");
  fields.set(id, {value: id === "radius" ? "54" : id === "angle" ? "0" : "",
    attrs:{}, events:{},
    setAttribute(k,v){ this.attrs[k]=v; },
    addEventListener(k,v){ this.events[k]=v; }});
}
const f = id => fields.get(id);
const ctx = vm.createContext({document:{getElementById:f}});
const calc = vm.runInContext(js + "\ncalc", ctx);
assert.match(f("motion").textContent,/backward/);
assert.match(f("range").textContent,/2\.060/);
f("rim-toggle").events.click();
assert.match(f("motion").textContent,/stopped/);
assert.match(f("range").textContent,/no backward interval/);
f("angle").value = "30";
f("angle").events.input();
assert.match(f("motion").textContent,/forward/);
f("flange-toggle").events.click();
assert.match(f("motion").textContent,/forward/);
f("angle").value = "15";
f("angle").events.input();
assert.match(f("motion").textContent,/backward/);
assert(Math.abs(Number(f("flange").attrs.r)-151.2)<1e-6);
f("radius").value = "60";
f("radius").events.input();
assert.notEqual(f("flange").attrs.r,"151.2");
const eps = 0.0001;
for(let radius=50; radius<=60; radius++) for(let angle=-55; angle<=55; angle++){
  const v=calc(angle,radius);
  const dx=(calc(angle+eps,radius).x-calc(angle-eps,radius).x)/(2*eps*Math.PI/180);
  assert(Math.abs(dx-v.h)<1e-7);
  assert.equal(Math.abs(angle)<v.limit, v.h<0);
}
assert(!/<script src|<link |fetch\s*\(|<iframe/i.test(html));
console.log("1,221 model positions, wheel slider, and radius controls passed.");
