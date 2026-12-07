/* Hollow Post: the same deterministic rules for the terminal and a future web UI. */
(function (root, factory) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.HollowPost = factory();
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const specs = [
    {name: "Counting Room", rows: ["..A#B","4.5..","C#.6#","3.2.1"], target:"46", budget:2},
    {name: "Sorting Floor", rows: [".3BC..","4.2#..","6D.A7.","...51.",".....#"], target:"24", budget:2},
    {name: "Switchback", rows: [".1AD...","E.7.3.#","..#C.6.","#B25...",".4.8..."], target:"27", budget:3},
  ];
  const deltas = [[0,1],[0,-1],[1,0],[-1,0]];
  function distances(rows, origin) {
    const byCell = Object.create(null);
    const queue = [origin];
    byCell[origin] = 0;
    for (let i = 0; i < queue.length; i++) {
      const [y,x] = queue[i];
      for (const [dy,dx] of deltas) {
        const next = [y+dy,x+dx], cell = rows[next[0]]?.[next[1]];
        if (cell && cell !== "#" && byCell[next] === undefined) {
          byCell[next] = byCell[queue[i]] + 1;
          queue.push(next);
        }
      }
    }
    return byCell;
  }
  function board({ name, rows, target, budget }) {
    if (!name || !rows.length || !rows[0].length || rows.some(r=>r.length!==rows[0].length || /[^A-Z1-9.#]/.test(r)))
      throw Error("Invalid map");
    if (!Number.isInteger(budget) || budget < 0) throw Error("Invalid budget");
    const where = {};
    rows.forEach((r,y)=>[...r].forEach((c,x)=>{
      if (c === "#" || c === ".") return;
      if (where[c]) throw Error("Repeated label");
      where[c] = [y,x];
    }));
    const probes = Object.keys(where).filter(c=>/[A-Z]/.test(c)).sort();
    const sockets = Object.keys(where).filter(c=>/[1-9]/.test(c)).sort();
    const pairs = sockets.flatMap((a,i)=>sockets.slice(i+1).map(b=>a+b));
    if (!probes.length || !pairs.includes(target) || budget > probes.length) throw Error("Invalid level");
    const counts = {};
    for (const p of probes) {
      const d = distances(rows,where[p]);
      if (Object.keys(d).length !== rows.join("").replaceAll("#","").length) throw Error("Disconnected map");
      counts[p] = Object.freeze(Object.fromEntries(sockets.map(s=>[s,d[where[s]]])));
    }
    return Object.freeze({name,rows:Object.freeze([...rows]),target,budget,probes:Object.freeze(probes),
      sockets:Object.freeze(sockets),pairs:Object.freeze(pairs),counts:Object.freeze(counts)});
  }
  const levels = Object.freeze(specs.map(board));
  function echo(level, station, pair) {
    if (!level.probes.includes(station) || !level.pairs.includes(pair)) throw Error("Unknown station or pair");
    return Object.freeze([...pair].map(s=>level.counts[station][s]).sort((a,b)=>a-b));
  }
  const same = (a,b) => a[0] === b[0] && a[1] === b[1];
  function possibilities(level, heard) {
    return level.pairs.filter(pair=>heard.every(({station,steps})=>same(echo(level,station,pair),steps)));
  }
  function start(level) {
    return Object.freeze({level, heard:Object.freeze([]), result:null, left:level.budget});
  }
  function act(state, type, label) {
    const {level,heard,left,result}=state;
    if (type === "reset") return {message:"The same two chimes are waiting.", state:start(level)};
    if (result) return {message:"Reset to try the same map again.",state};
    if (type === "ping") {
      const station = String(label).trim().toUpperCase();
      if (!level.probes.includes(station)) return {message:"Choose a station: "+level.probes.join(", ")+".",state};
      const previous = heard.find(h=>h.station===station);
      if (previous) return {message:station+" again: "+previous.steps.join(" and ")+" steps (free).",state};
      if (!left) return {message:"No new pings left. Make a guess or reset.",state};
      const steps = echo(level,station,level.target);
      const next = Object.freeze({level,heard:Object.freeze([...heard,Object.freeze({station,steps})]),result:null,left:left-1});
      return {message:station+": "+steps.join(" and ")+" steps.",state:next};
    }
    if (type === "guess") {
      const pair = [...String(label).replace(/\s+/g,"")].sort().join("");
      if (!level.pairs.includes(pair)) return {message:"Choose two distinct socket numbers from the map.",state};
      const success = pair===level.target;
      return {message:success?"Both chimes found!":"Not quite. Reset to try the same map.",
        state:Object.freeze({...state,result:success?"found":"missed"})};
    }
    return {message:"Unknown action.",state};
  }
  return Object.freeze({board,levels,echo,possibilities,start,act});
});
