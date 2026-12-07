const readline=require("node:readline");
const {rooms,start,cue,cell}=require("./engine");
const room=rooms[Number(process.argv[2]||1)-1];
if(!room){console.error("Use a room number from 1 to 3.");process.exit(2);}
let s=start(room);
function show() {
  const point=(pos,y,x)=>pos[0]===y&&pos[1]===x;
  const on=cell(room,s.echo);
  console.log(room.name+" | "+s.phase+" | "+s.beat+"/"+room.beats+" beats"+
    (s.phase!=="record"&&"ab".includes(on)?" | Shutter "+on.toUpperCase()+" open":""));
  console.log(room.rows.map((row,y)=>[...row].map((c,x)=>{
    const p=s.phase!=="record"&&point(s.porter,y,x), g=point(s.echo,y,x);
    return p&&g?"&":p?"@":g?"*":c;
  }).join(" ")).join("\n"));
  if(s.blocked) console.log("Blocked by "+(s.blocked==="#"?"a wall":"shutter "+s.blocked)+". The beat still counted.");
  if(s.phase==="won") console.log("Parcel delivered.");
  else if(s.phase==="missed") console.log("Too late. Retry this take or reset to record a new one.");
}
console.log("N E S W move, . waits. Record your echo (*) then lock. Deliver (@) to G while your echo holds plates a/b. & = both. Use retry, reset, or quit.");
show();
const input=readline.createInterface({input:process.stdin,output:process.stdout,terminal:process.stdin.isTTY});
input.on("line",txt=>{
  const k=txt.trim().toLowerCase();
  if(k==="quit")return input.close();
  if(/^(lock|retry|reset)$/.test(k)) s=cue(s,k);
  else if(/^[nesw.]+$/.test(k)) s=[...k.toUpperCase()].reduce(cue,s);
  else if(k!=="map")console.log("Choose a move, lock, retry, reset, map, or quit.");
  show();
});
