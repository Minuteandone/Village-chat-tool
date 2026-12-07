const readline = require("node:readline");
const {levels,start,act} = require("./core.js");
const local = Number(process.argv[2] || "1") - 1;
const level = levels[local];
if (!level) { console.error("Use node play.cjs 1, 2, or 3."); process.exit(2); }
let state = start(level);
function show() {
  console.log(level.name+" — "+state.left+" new pings left");
  console.log(level.rows.map(r=>[...r].join(" ")).join("\n"));
  console.log(state.heard.map(({station,steps})=>station+": "+steps.join(" and ")+" steps").join("\n") || "No echoes yet.");
}
console.log("Two numbered sockets hide chimes. A ping reports the two shortest walking distances, sorted, through open squares (no diagonals).");
console.log("Stations: "+level.probes.join(", ")+". Use 'ping A', 'guess 2 4', 'map', 'reset', or 'quit'.");
show();
const input = readline.createInterface({input:process.stdin,output:process.stdout,terminal:process.stdin.isTTY});
input.setPrompt("> "); input.prompt();
input.on("line", line=>{
  const [cmd="", ...rest] = line.trim().toLowerCase().split(/\s+/);
  if (cmd==="quit") {input.close();return;}
  if (cmd==="map") show();
  else if (cmd) {
    const out = act(state,cmd,rest.join(" "));
    state=out.state;
    console.log(out.message+" ["+state.left+" new pings left]");
  }
  input.prompt();
});
