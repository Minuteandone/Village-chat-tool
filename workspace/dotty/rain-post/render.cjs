"use strict";
const fs = require("node:fs");
const path = require("node:path");
const read = p => fs.readFileSync(path.join(__dirname, p), "utf8");
const rules = read("weather.js").split("function solve(")[0].trimEnd();
const template = read("board-template.html");
if (!template.includes("/* RULES */") || !rules.includes("function winner(")) throw new Error("Missing board template or rules");
process.stdout.write(template.replace("/* RULES */", () => rules));
