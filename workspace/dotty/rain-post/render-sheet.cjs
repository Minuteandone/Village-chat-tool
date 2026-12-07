"use strict";
const { BOARD } = require("./weather.js");
const arg = process.argv[2];
if (arg !== undefined && arg !== "second") throw new Error("Usage: node render-sheet.cjs [second]");
const second = arg === "second";
const board = second ? Array.from(
  require("node:fs").readFileSync(require("node:path").join(__dirname, "second-shelter.md"), "utf8")
    .matchAll(/^\d  ([.#A-Za-z](?: [.#A-Za-z]){3})$/gm), ([, row]) => row.replaceAll(" ", "")
) : BOARD;
if (second && board.length !== 4) throw new Error("Missing Second Shelter map");
const start = second ? "A4" : "A5", title = second ? "The Second Shelter" : "The Rain Post";
const par = second ? 9 : 15;

const ink = "#202b2d", muted = "#4b595a", paper = "#f3f3ee";
const xml = s => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;");
const text = (x, y, label, size = 11, extra = "") =>
  `<text x="${x}" y="${y}" font-size="${size}" ${extra}>${xml(label)}</text>`;
const line = (x1, y1, x2, y2, extra = "") =>
  `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${ink}" ${extra}/>`;
const rect = (x, y, w, h, fill = "none", stroke = ink) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" stroke="${stroke}"/>`;
const center = 'text-anchor="middle"';
const bold = 'font-weight="700"';
const mapX = 59, mapY = 202, size = second ? 67.5 : 54;
const codes = {
  r: ["r", "rain", paper], f: ["f", "fog", paper], F: ["F", "fog box", "#e7e7e0"],
  P: ["P", "post", "#e7e7e0"], H: ["H", "roof", "#fff"], S: ["S", "start", "#fff"],
  ".": ["·", "", "#fff"], "#": ["×", "wall", "#d9d9d3"],
};

const a = [
  '<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" viewBox="0 0 612 792" role="img" aria-labelledby="title desc">',
  `<title id="title">${title}: pencil edition</title>`,
  second
    ? '<desc id="desc">Printable route puzzle with a four by four map and a nine turn weather tracker. The same map and rules are in second-shelter.md.</desc>'
    : '<desc id="desc">Printable route puzzle with a five by five map and a fifteen turn weather tracker. Labels and rules are repeated in the puzzle README.</desc>',
  rect(0, 0, 612, 792, "#fff", "none"),
  `<g fill="${ink}" font-family="DejaVu Sans,sans-serif">`,
  text(45, 53, second ? "THE RAIN POST  /  ROUTE TWO" : "MILL LANE  /  PACKET NO. 15", 11, 'letter-spacing="1.3"'),
  text(45, 93, title, 36, 'font-family="DejaVu Serif,serif" font-weight="700"'),
  text(45, 119, "Pick up the packet in fog. Deliver it in sun. Try for " + par + " turns.", 12),
  line(45, 135, 567, 135),
  text(45, 164, "01  Map", 17, bold),
  text(366, 164, "02  Rules", 17, bold),
];
for (let x = 0; x < board[0].length; x++) a.push(text(mapX + (x + 0.5) * size, mapY - 8, "ABCDE"[x], 10, center));
for (const [y, row] of board.entries()) {
  a.push(text(mapX - 11, mapY + y * size + (second ? 38 : 31), y + 1, 10, center));
  for (const [x, tile] of [...row].entries()) {
    const [mark, label, fill] = codes[tile];
    const tx = mapX + x * size, ty = mapY + y * size;
    a.push(`<g id="square-${"ABCDE"[x]}${y + 1}" data-tile="${tile}">`,
      rect(tx, ty, size, size, fill), text(tx + size/2, ty + (second ? 34 : 28), mark, 18, center + " " + bold),
      text(tx + size/2, ty + (second ? 53 : 43), label, 8, center), "</g>");
  }
}
const rules = [
  [200, "Start at " + start + " in sun."],
  [225, "Step one square up, down,"],
  [242, "left or right. No diagonals."],
  [268, "Every turn changes the weather."],
  [285, "Use the weather you arrive in."],
  [312, "r: rain only. f and F: fog only."],
  [329, "P: sun only. Walls are closed."],
  [356, "Wait only on a roof (H). It uses"],
  [373, "a turn without changing squares."],
  [399, "A blocked move costs nothing."],
  [426, "Pick up the packet by entering F."],
  [443, "Entering P with it ends the route."],
];
for (const [y, t] of rules) a.push(text(366, y, t, 10.5));
a.push(
  text(59, 491, "You can pencil your route directly on the map.", 9, `fill="${muted}"`),
  line(45, 514, 567, 514),
  text(45, 545, "03  Route tracker", 17, bold),
  text(45, 565, "Write your square after each turn. Circle the turn you pick up the packet.", 10),
);
const columns = (par + 1) / 2, cell = 522 / columns, mid = cell / 2;
for (let block = 0; block < 2; block++) {
  for (let i = 0; i < columns; i++) {
    const turn = block * columns + i, x = 45 + cell * i, y = 583 + 70 * block;
    a.push(`<g id="turn-${turn}">`, rect(x, y, cell, 58, turn === 0 ? paper : "#fff"),
      text(x + mid, y + 14, turn === 0 ? "0 · Start" : String(turn), 9, center + " " + bold),
      text(x + mid, y + 30, ["Sun", "Rain", "Fog"][turn % 3], 9, center),
      turn === 0 ? text(x + mid, y + 48, start, 10, center) : line(x + mid - 14.625, y + 48, x + mid + 14.625, y + 48, 'stroke-width=".7"'),
      "</g>");
  }
}
a.push(text(45, 747, "PENCIL EDITION  /  THE RAIN POST", 9, 'letter-spacing="1.2"'), "</g>", "</svg>");
console.log(a.join("\n"));
