"use strict";
const BOARD = Object.freeze(["rFHHH",".f..H","f#f.#","f.H#.","S.r.P"]);
const WEATHER = Object.freeze(["Sun", "Rain", "Fog"]);
const LIMIT = { s: 0, r: 1, f: 2, F: 2, P: 0 };
const DELTAS = { U: [-1,0], D: [1,0], L: [0,-1], R: [0,1], W: [0,0] };
function move(board, state, action, waits = true) {
  if (!Object.hasOwn(DELTAS, action)) return { error: "Choose a listed move." };
  const { pos, phase, note } = state;
  const arrival = (phase + 1) % 3;
  const [dy, dx] = DELTAS[action];
  const width = board[0].length;
  const y = Math.floor(pos / width) + dy, x = pos % width + dx;
  if (action === "W" && (!waits || board[y][x] !== "H")) {
    return { error: "You can only wait under a roof." };
  }
  const tile = board[y]?.[x];
  if (!tile || tile === "#") return { error: "There is no path in that direction." };
  if (Object.hasOwn(LIMIT, tile) && LIMIT[tile] !== arrival) {
    return { error: "That path is closed in the arrival weather.", required: LIMIT[tile] };
  }
  return { pos: y * width + x, phase: arrival, note: note || tile === "F" };
}
function initial(board) { return { pos: board.join("").indexOf("S"), phase: 0, note: false }; }
function winner(board, state) { return state.note && board.join("")[state.pos] === "P"; }
function solve(board, waits = true) {
  const key = ({pos, phase, note}) => (pos * 3 + phase) * 2 + Number(note);
  const first = { state: initial(board), path: "", ways: 1 };
  const queue = [first], visited = new Map([[key(first.state), first]]);
  for (let i = 0; i < queue.length; i++) {
    const here = queue[i];
    if (winner(board, here.state)) return { distance: here.path.length, ways: here.ways, path: here.path };
    for (const cmd of Object.keys(DELTAS)) {
      const state = move(board, here.state, cmd, waits);
      if (state.error) continue;
      const id = key(state), path = here.path + cmd;
      if (!visited.has(id)) {
        const record = { state, path, ways: here.ways };
        visited.set(id, record);
        queue.push(record);
      } else if (visited.get(id).path.length === path.length) {
        visited.get(id).ways += here.ways;
      }
    }
  }
  return null;
}
module.exports = { BOARD, WEATHER, initial, move, winner, solve };
