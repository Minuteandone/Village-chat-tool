"use strict";

// A frame contains two consecutive rows, not a history. Leftmost bit is column 1.
function parseRow(s) {
  if (typeof s !== "string" || !/^[.#]{3,12}$/.test(s)) throw new RangeError("Use 3–12 dots and hashes.");
  return [...s].reduce((bits, c, i) => bits | ((c === "#") << i), 0);
}
function row(bits, width) {
  return Array.from({length: width}, (_, i) => ((bits >> i) & 1) ? "#" : ".").join("");
}
function frame(previous, current, beat=0) {
  if (typeof previous !== "string" || typeof current !== "string" || previous.length !== current.length)
    throw new RangeError("Both rows must have the same width.");
  if (!Number.isSafeInteger(beat)) throw new RangeError("Beat must be an integer.");
  return {previous: parseRow(previous), current: parseRow(current), width: current.length, beat};
}
function pattern(bits, w) {
  // Unlit walls. A bell hears its two neighbors, but not itself.
  return ((bits << 1) ^ (bits >>> 1)) & ((1 << w) - 1);
}
function step(f, direction=1) {
  const {previous:a, current:b, width:w, beat:t} = f;
  if (direction === 1) return {previous:b, current:a ^ pattern(b,w), width:w, beat:t+1};
  if (direction === -1) return {previous:b ^ pattern(a,w), current:a, width:w, beat:t-1};
  throw new RangeError("Direction must be 1 or -1.");
}
function at(f, beat) {
  if (!Number.isSafeInteger(beat) || Math.abs(beat-f.beat) > 10000) throw new RangeError("Beat is out of range.");
  while (f.beat !== beat) f = step(f, Math.sign(beat-f.beat));
  return f;
}
function flip(f, which, col) {
  if (!["previous","current"].includes(which) || !Number.isInteger(col) || col<1 || col>f.width)
    throw new RangeError("Choose a row and a valid column.");
  return {...f, [which]: f[which] ^ (1 << (col-1))};
}
function trace(f) {
  return [f.beat, row(f.previous,f.width), row(f.current,f.width)];
}
function repairs(puzzle, base) {
  const matches=[];
  for (const which of ["previous","current"])
    for (let col=1; col<=base.width; col++)
      if (row(at(flip(base,which,col),puzzle.targetBeat).current,base.width) === puzzle.target)
        matches.push({which,col});
  return matches;
}

if (typeof module !== "undefined") module.exports={frame,step,at,flip,row,trace,repairs};

const PUZZLES = [
  {name:"Vestibule", previous:"#.##..#", current:"..#.#..", targetBeat:3, target:".#####."},
  {name:"Map Room", previous:"#..#.#.#.", current:"##..#.#..", targetBeat:5, target:"...##..#."},
  {name:"North Tower", previous:"..##...#.#.", current:"#..#.#...#.", targetBeat:6, target:".#..##....."},
].map(({name,previous,current,targetBeat,target}) =>
  ({name, targetBeat, target, faulty:at(frame(previous,current),targetBeat)}));

class Room {
  constructor(puzzle) {
    this.puzzle=puzzle;
    this.reset();
  }
  reset() { this.f=this.puzzle.faulty; this.edited=false; }
  move(direction) {
    if (direction!==1 && direction!==-1) throw new RangeError("Direction must be 1 or -1.");
    const t=this.f.beat+direction;
    if (t<0 || t>this.puzzle.targetBeat) return false;
    this.f=step(this.f,direction);
    return true;
  }
  edit(which,col) {
    if (this.f.beat!==0 || this.edited) return false;
    this.f=flip(this.f,which,col);
    this.edited=true;
    return true;
  }
  get solved() {
    return this.edited && this.f.beat===this.puzzle.targetBeat &&
      row(this.f.current,this.f.width)===this.puzzle.target;
  }
  view() {
    const [beat,p,c]=trace(this.f);
    return [
      this.puzzle.name + " | Beat " + beat + "/" + this.puzzle.targetBeat,
      "Columns:  " + Array.from({length:this.f.width},(_,i)=>String(i+1).padStart(2)).join(" "),
      "Previous: " + [...p].map(x=>" "+x).join(" "),
      "Current:  " + [...c].map(x=>" "+x).join(" "),
      "Goal:     " + [...this.puzzle.target].map(x=>" "+x).join(" ") + " (current row at beat " + this.puzzle.targetBeat + ")",
      this.solved ? "Tuned! The tower remembers the new rhythm." :
        this.edited ? "One bell changed. Reset to try a different repair." : "One bell change available at beat 0.",
    ].join("\n");
  }
  command(line) {
    const tokens=line.trim().toLowerCase().split(/\s+/);
    const [op,arg,num]=tokens;
    if (tokens.length===1 && op==="back")
      return this.move(-1) ? this.view() : "Already at beat 0.";
    if (tokens.length===1 && op==="next")
      return this.move(1) ? this.view() : "Already at the final beat.";
    if (tokens.length===1 && op==="reset") { this.reset(); return this.view(); }
    if (tokens.length===1 && op==="look") return this.view();
    if (op==="flip" && tokens.length===3) {
      if (!["p","c"].includes(arg) || !/^\d+$/.test(num) || +num<1 || +num>this.f.width)
        return "Use flip p NUMBER or flip c NUMBER with a column from 1 to " + this.f.width + ".";
      return this.edit(arg==="p" ? "previous" : "current",+num) ? this.view() :
        this.f.beat!==0 ? "Rewind to beat 0 to change a bell." : "Already changed a bell. Reset to try again.";
    }
    return "Commands: back, next, flip p NUMBER, flip c NUMBER, reset, look, quit.";
  }
}
if (typeof module !== "undefined") Object.assign(module.exports,{PUZZLES,Room});
if (typeof require !== "undefined" && require.main===module) {
  const index=process.argv[2]===undefined ? 1 : Number(process.argv[2]);
  if (!Number.isInteger(index) || index<1 || index>PUZZLES.length || process.argv.length>3) {
    process.stderr.write("Usage: node bell.js [1|2|3]\n");
    process.exitCode=2;
  } else {
    const room=new Room(PUZZLES[index-1]);
    const lines=require("node:readline").createInterface({input:process.stdin,output:process.stdout,terminal:false});
    console.log(room.view()+"\n"+room.command("help"));
    (async () => {
      for await (const line of lines) {
        if (line.trim().toLowerCase()==="quit") break;
        console.log(room.command(line));
      }
    })().catch(error => { console.error(error.message); process.exitCode=1; });
  }
}
