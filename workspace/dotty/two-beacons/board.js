"use strict";
const $ = (id) => document.getElementById(id);
const node = (tag, label = "") => {
  const el = document.createElement(tag);
  el.textContent = label;
  return el;
};
const names = ["neither", "South only", "North only", "both"];
const north = [$("np"), $("nf")], south = [$("sp"), $("sf")];
const room = $("room"), list = $("reports"), feedback = $("status");
let cards, selected, checked;

function setOptions(select, values, desired) {
  select.replaceChildren(...values.map(([value, label]) => {
    const option = node("option", label);
    option.value = value;
    return option;
  }));
  select.value = values.some(([value]) => String(value) === String(desired))
    ? String(desired) : String(values[0][0]);
}
function ints(values) {
  return values.map(v => [v, String(v)]);
}
function phase(dial, desired) {
  setOptions(dial[1], ints(Array.from({length: +dial[0].value}, (_, i) => i)), desired);
}
function flash(tick) {
  return 2 * (tick % +north[0].value === +north[1].value)
      + (tick % +south[0].value === +south[1].value);
}
function render() {
  const tick = cards[selected].tick;
  const active = flash(tick);
  $("tick-label").textContent = "At tick " + tick;
  [["north-lamp", "North", 2], ["south-lamp", "South", 1]].forEach(([id, name, bit]) => {
    const on = Boolean(active & bit);
    $(id).classList.toggle("on", on);
    $(id).textContent = name + (on ? " lit" : " dark");
  });
  const bad = [];
  cards.forEach(({tick, code, row, button, prediction}, i) => {
    const value = flash(tick);
    const conflict = !DATA.cut[code].includes(value);
    if (conflict) bad.push(tick);
    button.setAttribute("aria-pressed", String(i === selected));
    prediction.textContent = names[value] + (checked && conflict ? " · conflicts" : "");
    row.classList.toggle("clash", checked && conflict);
  });
  feedback.textContent = checked ? (bad.length
    ? "Conflicts at ticks: " + bad.join(", ") + "."
    : "Both beacons match every report. Safe passage!") : "";
}
function makeHints() {
  const labels = ["Hint 1: Where to start", "Hint 2: What to try next"];
  $("hints").replaceChildren(...DATA.hints[room.value].map((text, i) => {
    const hint = node("details");
    hint.append(node("summary", labels[i]), node("p", text));
    return hint;
  }));
}
function reset(reloadHints = false) {
  if (reloadHints) makeHints();
  const [, periodsN, periodsS, records] = DATA.rooms[room.value];
  setOptions(north[0], ints(periodsN), periodsN[0]);
  setOptions(south[0], ints(periodsS), periodsS[0]);
  phase(north, 0);
  phase(south, 0);
  selected = 0;
  checked = false;
  cards = records.map(([tick, code], i) => {
    const row = node("tr");
    row.classList.toggle("fog", code === "fog");
    const tickCell = node("th");
    tickCell.scope = "row";
    const button = node("button", String(tick));
    button.type = "button";
    button.setAttribute("aria-label", "Tick " + tick);
    button.addEventListener("click", () => { selected = i; render(); });
    tickCell.append(button);
    const prediction = node("td");
    row.append(tickCell, node("td", DATA.label[code]), prediction);
    return {row, button, prediction, tick, code};
  });
  list.replaceChildren(...cards.map(x => x.row));
  render();
}
function changed() {
  checked = false;
  render();
}
for (const dial of [north, south]) {
  dial[0].addEventListener("change", () => { phase(dial, dial[1].value); changed(); });
  dial[1].addEventListener("change", changed);
}
$("check").addEventListener("click", () => { checked = true; render(); });
$("reset").addEventListener("click", () => reset());
room.addEventListener("change", () => reset(true));
setOptions(room, Object.entries(DATA.rooms).map(([key, [title]]) => [key, title]), "glass");
reset(true);
