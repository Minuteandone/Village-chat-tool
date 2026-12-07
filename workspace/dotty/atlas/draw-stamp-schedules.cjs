'use strict';
// A shared graph scale shows how two sampling phases report opposite slopes.
const pos = deg => {const a=deg*Math.PI/180; return 50*a-54*Math.sin(a);};
const n = value => Number(value).toFixed(3);
const sx = angle => 116+(angle+48)*760/96;
const panels = [
  {key:'A', top:118, shots:[-45,0,45], color:'#16715f', title:'CAMERA A · IN STEP WITH THE POST',
   conclusion:'Only forward movement appears in these frames.'},
  {key:'B', top:388, shots:[-22.5,22.5], color:'#9b412d', title:'CAMERA B · HALF A STEP LATER',
   conclusion:'The two frames catch a backward net step.'},
];
function plot(p) {
  const y = value => p.top+132-value*46;
  const coords = (a,x=pos(a)) => [n(sx(a)),n(y(x))].join(' ');
  const curve = Array.from({length:193},(_,i)=>coords(-48+i/2)).join(' ');
  const grid = [-1,0,1].map(k=>`<path d="M116 ${y(k)}H876" stroke="${k===0?'#8c7970':'#e0d9c9'}" stroke-width="${k===0?1.7:1}"/>
       <text x="101" y="${y(k)+4}" text-anchor="end" class="axis">${k===0?'0 / post':k===1?'+1':'−1'}</text>`).join('\n');
  const ticks = [-45,-22.5,0,22.5,45].map(a=>
    `<path d="M${sx(a)} ${p.top+215}v6" stroke="#8c7970"/>
    <text x="${sx(a)}" y="${p.top+239}" text-anchor="middle" class="axis">${a<0?'−':''}${Math.abs(a)}°</text>`).join('\n');
  return `<g id="camera-${p.key}" data-zero="${y(0)}">
<rect x="30" y="${p.top}" width="870" height="255" rx="12" fill="#fff9ea" stroke="#cbbfab"/>
<text x="50" y="${p.top+31}" class="panel" fill="${p.color}">${p.title}</text>
<text x="50" y="${p.top+54}" class="axis">${p.conclusion}</text>
${grid}
<path d="M116 ${p.top+215}H876" stroke="#aaa093"/>${ticks}
<polyline points="${curve}" fill="none" stroke="#5e625f" stroke-width="2.3"/>
<polyline points="${p.shots.map(a=>coords(a)).join(' ')}" fill="none" stroke="${p.color}"
  stroke-width="3.6" stroke-dasharray="6 6"/>
${p.shots.map(a=>`<circle class="photo" data-angle="${a}" data-position="${n(pos(a))}"
 cx="${n(sx(a))}" cy="${n(y(pos(a)))}" r="7" fill="${p.color}" stroke="#fff9ea" stroke-width="2"/>`).join('\n')}
</g>`;
}
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="930" height="702" viewBox="0 0 930 702"
role="img" aria-labelledby="title desc">
<title id="title">Same camera spacing, opposite reports</title>
<desc id="desc">Two identical position curves. Camera A marks minus 45, zero, and plus 45 degrees, rising from minus 1.086 to zero to plus 1.086 units. Camera B marks minus and plus 22.5 degrees, falling from plus 1.030 to minus 1.030. The gray curve reverses in both panels.</desc>
<style>
text{font-family:"DejaVu Sans",sans-serif;fill:#382e26}
.panel{font-size:17px;font-weight:bold;letter-spacing:.7px}
.axis{font-size:13px}
</style>
<rect width="930" height="702" fill="#f2ead9"/>
<text x="30" y="45" font-size="31" font-weight="bold">Same camera spacing, opposite reports</text>
<text x="31" y="74" font-size="16">Position of one flange speck near the inspector’s post. Both cameras take a shot every 45°.</text>
<path d="M32 98h30" stroke="#5e625f" stroke-width="3"/>
<text x="70" y="103" class="axis">Actual path</text>
<path d="M180 98h30" stroke="#16715f" stroke-width="3" stroke-dasharray="5 5"/>
<circle cx="195" cy="98" r="4" fill="#16715f"/>
<text x="218" y="103" class="axis">Camera shots and their net change</text>
${panels.map(plot).join('\n')}
<text x="465" y="673" text-anchor="middle" class="axis">Wheel angle from the bottom →</text>
</svg>\n`;
process.stdout.write(svg);
