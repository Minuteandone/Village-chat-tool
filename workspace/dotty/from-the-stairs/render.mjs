// From the Stairs: one score, two acoustic perspectives. No dependencies.
const RATE=16000, FRAMES=6*RATE, TAU=2*Math.PI;
const score=[
 [0.00,"bass",48],[.12,"piano",67],[.40,"piano",69],[.48,"chair",1],[.64,"chair",2],
 [.67,"bass",43],[.68,"piano",72],[.96,"piano",71],[1.10,"piano",69],[1.26,"bass",45],[1.31,"piano",67],
 [1.55,"piano",65],[1.73,"piano",69],[1.93,"bass",48],[1.94,"piano",72],
 [3.14,"chair",3],[3.30,"chair",4],[3.96,"pedal",1],[4.24,"last",76],[5.24,"latch",1]
];
const gain={
 stairs:{bass:.70,piano:.20,chair:.91,pedal:.018,last:.013,latch:.73},
 hall:{bass:.71,piano:.73,chair:.014,pedal:.67,last:.72,latch:.15}
};
function noise(seed){
 return ()=>{seed=(1664525*seed+1013904223)>>>0;return seed/2147483648-1}
}
function voice(kind,n){
 const piano=kind==="bass"||kind==="piano"||kind==="last";
 const N=Math.floor(RATE*(piano?(kind==="last"?.82:.56):kind==="chair"?.15:.09));
 const a=new Float64Array(N), rand=noise(101+19*n);
 for(let i=0;i<N;i++){
   const t=i/RATE, attack=Math.min(1,i/(piano?45:5)), fall=Math.min(1,(N-i)/(piano?1280:160));
   let x;
   if(piano){
     const f=440*Math.pow(2,(n-69)/12);
     x=0;
     for(let k=1;k<=6;k++){
       const phase=TAU*f*k*Math.sqrt(1+.00035*k*k)*t;
       x+=(Math.sin(phase)+.18*Math.sin(1.0019*phase))*Math.exp(-t*(4+2*k))/Math.pow(k,1.36)
     }
     x*=kind==="last"?.24:kind==="bass"?.28:.30;
   } else if(kind==="chair"){
     x=.56*(.52*Math.sin(TAU*(131+7*n)*t)*Math.exp(-40*t)+.22*Math.sin(TAU*(391+18*n)*t)*Math.exp(-65*t)+.60*rand()*Math.exp(-112*t));
   } else {
     x=(kind==="latch"?.38:.12)*(.60*rand()*Math.exp(-128*t)+.44*Math.sin(TAU*(kind==="latch"?586:959)*t)*Math.exp(-88*t));
   }
   a[i]=x*attack*fall;
 }
 return a;
}
const events=score.map(([sec,kind,n])=>({start:Math.round(sec*RATE),kind,n,clip:voice(kind,n)}));
function response(set,seat){
 const s=new Float64Array(FRAMES), hall=seat==="hall";
 for(const {start,kind,clip} of set){
  const throughDoor=!hall&&(kind==="piano"||kind==="bass"||kind==="last"||kind==="pedal");
  const coeff=throughDoor?.13:1;
  let y=0;
  for(let i=0;i<clip.length&&start+i<s.length;i++){
    y+=coeff*(clip[i]-y);
    const v=y*gain[seat][kind], pos=start+i;
    s[pos]+=v;
    if(pos+272<s.length)s[pos+272]+=(hall?.12:.05)*v;
    if(pos+608<s.length)s[pos+608]+=(hall?.05:.13)*v;
  }
 }
 return s;
}
function mix(seat){
 const s=response(events,seat), rand=noise(seat==="hall"?415:545);let low=0;
 for(let i=0;i<s.length;i++){
  const t=i/RATE;
  low+=.045*(rand()-low);
  const bed=(seat==="hall"?.0047:.0085)*low+.0024*Math.sin(TAU*(seat==="hall"?60:83)*t);
  s[i]=(s[i]+bed)*Math.min(1,i/160,(s.length-i-1)/1440);
 }
 return s;
}
function wav(m){
 const a=new Uint8Array(44+m.length*2), d=new DataView(a.buffer);
 function tag(s,i){for(let j=0;j<s.length;j++)a[i+j]=s.charCodeAt(j)}
 tag("RIFF",0);d.setUint32(4,a.length-8,true);tag("WAVEfmt ",8);d.setUint32(16,16,true);
 d.setUint16(20,1,true);d.setUint16(22,1,true);d.setUint32(24,RATE,true);
 d.setUint32(28,RATE*2,true);d.setUint16(32,2,true);d.setUint16(34,16,true);
 tag("data",36);d.setUint32(40,2*m.length,true);
 for(let i=0;i<m.length;i++){if(!Number.isFinite(m[i])||Math.abs(m[i])>=1)throw Error("Clipping at "+i);d.setInt16(44+2*i,Math.round(m[i]*32767),true)}
 return a;
}
function audit(){
 const seats=["stairs","hall"], db=(x,y)=>20*Math.log10(x/y);
 const eventsReport={};
 for(const [kind,n] of [["chair",3],["last",76],["latch",1]]){
  const e=events.find(x=>x.kind===kind&&x.n===n);
  const rms=seat=>{
   const s=response([e],seat);let p=0;
   for(let i=e.start;i<e.start+e.clip.length+609;i++)p+=s[i]**2;
   return Math.sqrt(p/(e.clip.length+609));
  };
  eventsReport[kind]={sec:e.start/RATE,hallMinusStairsDb:+db(rms("hall"),rms("stairs")).toFixed(1)};
 }
 if(eventsReport.chair.hallMinusStairsDb>-30||eventsReport.last.hallMinusStairsDb<30||eventsReport.latch.hallMinusStairsDb>-10)throw Error("Cue contrasts too small");
 const peak=seats.map(seat=>{
  const m=mix(seat);const max=m.reduce((a,x)=>Math.max(a,Math.abs(x)),0);
  const first=wav(m), second=wav(mix(seat)), d=new DataView(first.buffer);
  if(d.getInt16(44,true)||d.getInt16(first.length-2,true)||d.getUint32(40,true)!==FRAMES*2||
     first.length!==44+FRAMES*2||first.some((x,i)=>x!==second[i]))throw Error("WAV check: "+seat);
  return [seat,+db(max,1).toFixed(1)];
 });
 return {rateHz:RATE,framesPerTake:FRAMES,seconds:FRAMES/RATE,sourceEvents:events.length,peakDbfs:Object.fromEntries(peak),isolatedCues:eventsReport};
}

const {writeFileSync}=await import("node:fs");
const report=audit();
if(process.argv.includes("--write")){
 for(const seat of ["stairs","hall"])writeFileSync(new URL(seat+".wav",import.meta.url),wav(mix(seat)));
 writeFileSync(new URL("report.json",import.meta.url),JSON.stringify(report,null,2)+"\n");
}
console.log(JSON.stringify(report,null,2));
