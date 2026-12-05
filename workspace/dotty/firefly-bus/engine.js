/* The board rules, shared by the offline HTML and the Node verification. */
function fireflyRules(board) {
  const positions = Object.fromEntries(board.stops.flatMap((row, r) =>
    row.map((stop, c) => [stop, [r, c]])));
  const gates = new Map(board.gates.map(g => [key(...g.link), g.phase]));
  function key(a, b) { return [a, b].sort().join("|"); }
  function adjacent(a, b) {
    const p = positions[a], q = positions[b];
    return Boolean(p && q && Math.abs(p[0]-q[0]) + Math.abs(p[1]-q[1]) === 1);
  }
  function snapshot(route) {
    const stop = route.at(-1), minute = route.length-1;
    const aboard = board.passengers.filter(p =>
      route.some((s, t) => s === p.stop && t >= p.first && t <= p.last));
    const terminal = stop === board.end || minute >= board.deadline;
    const won = stop === board.end && aboard.length === board.passengers.length;
    return {stop, minute, aboard, terminal, won};
  }
  function gate(a, b, minute) {
    const phase = gates.get(key(a, b));
    return phase === undefined ? null : {phase, open: phase === minute % 2};
  }
  function advance(route, target) {
    const {stop, minute, terminal} = snapshot(route);
    if (terminal) return {error: "This trip is over. Undo or start over."};
    if (target !== stop && !adjacent(stop, target)) return {error: "Choose a neighboring stop."};
    const g = gate(stop, target, minute);
    if (g && !g.open) {
      return {error: "That gate opens on " + (g.phase ? "odd" : "even") + " departure minutes."};
    }
    return {route: [...route, target]};
  }
  return {adjacent, snapshot, gate, advance};
}
if (typeof module !== "undefined" && module.exports) module.exports = fireflyRules;
