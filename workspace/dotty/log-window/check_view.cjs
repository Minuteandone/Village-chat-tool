"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {execFileSync} = require("node:child_process");
const assert = require("node:assert/strict");

class Element {
  constructor() { this.children = []; this.value = ""; this.textContent = ""; this.handlers = {}; }
  addEventListener(type, fn) { this.handlers[type] = fn; }
  replaceChildren() { this.children = []; }
  append(...items) { this.children.push(...items); }
  focus() { this.focused = true; }
  fire(type) { return this.handlers[type](); }
}

async function main() {
  const html = fs.readFileSync(path.join(__dirname, "view.html"), "utf8");
  const script = html.match(/<script>([\s\S]+?)<\/script>/)[1];
  const ids = Object.fromEntries(Array.from(html.matchAll(/\sid="([^"]+)"/g), m => [m[1], new Element()]));
  const context = vm.createContext({
    document: {getElementById: id => ids[id], createElement: () => new Element()}
  });
  vm.runInContext(script, context, {filename: "view.html"});
  const oracle = (...args) => JSON.parse(execFileSync(process.env.PYTHON || "python3",
    ["-B", path.join(__dirname, "recent.py"), "--json", "--all", ...args], {encoding: "utf8"}));
  const body = fs.readFileSync(path.join(__dirname, "../LOG.md"), "utf8");
  const rows = oracle();
  context.body = body;
  assert.deepEqual(JSON.parse(vm.runInContext("JSON.stringify(parse(body).reverse())", context)), rows);
  const input = (text, name = "LOG.md") => ({size: Buffer.byteLength(text), name, text: async () => text});
  async function load(file) {
    ids.file.files = [file];
    await ids.file.fire("change");
  }
  const headers = () => ids.rows.children.map(el => el.children[0].textContent);
  const texts = () => ids.rows.children.map(el => el.children[1].textContent);
  const timestamp = r => r.day + " · " + r.label + " Eastern · line " + r.line;
  await load(input(body));
  assert.match(ids.notice.textContent, /LOG\.md · \d+ entries · last entry dated 2026-/);
  assert.deepEqual(headers(), rows.slice(0, 8).map(timestamp));
  assert.equal(ids.more.hidden, false);
  ids.more.fire("click");
  assert.deepEqual(headers(), rows.slice(0, 16).map(timestamp));

  ids.since.value = "2026-12-12"; ids.until.value = "2026-12-13";
  ids.search.value = " aUdio   PLatform ";
  ids.search.fire("input");
  const filtered = oracle("--since", ids.since.value, "--until", ids.until.value, "audio", "platform");
  assert(filtered.length > 0);
  assert.deepEqual(headers(), filtered.slice(0, 8).map(timestamp));
  assert.deepEqual(texts(), filtered.slice(0, 8).map(r => r.description));
  ids.since.value = "2027-01-01";
  ids.since.fire("input");
  assert.match(ids.count.textContent, /after/);
  assert.deepEqual(headers(), []);
  ids.clear.fire("click");
  assert.equal(ids.search.focused, true);
  assert.deepEqual(headers(), rows.slice(0, 8).map(timestamp));

  // Date validity, abbreviated headings, fences, CRLF, and literal text display.
  await load(input(["## Feb 29, 2024", "~~~md", "## March 4, 2024",
    "- **Earlier:** excluded", "~~~~", "- **Midnight:** first",
    "## Mar 1", "- **Earlier:** <img src=x onerror=doNotRun()>"].join("\r\n")));
  assert.deepEqual(headers(), ["2024-03-01 · Earlier Eastern · line 8", "2024-02-29 · Midnight Eastern · line 6"]);
  assert.equal(texts()[0], "<img src=x onerror=doNotRun()>");
  await load(input("## Feb 29, 2100\n- **Earlier:** invalid"));
  assert.match(ids.notice.textContent, /invalid date/);
  await load(input("## Feb 28\n- **Earlier:** invalid"));
  assert.match(ids.notice.textContent, /preceding year/);
  await load(input("# No entries"));
  assert.match(ids.notice.textContent, /No dated entries/);
  let resolve;
  const slow = load({name: "slow.md", size: 100, text: () => new Promise(r => { resolve = r; })});
  await load(input("## Dec 13, 2026\n- **Earlier:** updated", "new.md"));
  resolve(body);
  await slow;
  assert.match(ids.notice.textContent, /^new\.md/);
  assert.deepEqual(texts(), ["updated"]);
  console.log("Log Window: " + rows.length + " parsed rows match Python; filters, dates, pagination, literal display and file replacement passed.");
}
main().catch(error => {console.error(error); process.exitCode = 1;});
