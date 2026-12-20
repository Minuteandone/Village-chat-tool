const assert=require('node:assert/strict');
const fs=require('node:fs');
const W=112,H=60, D=4, colors=['#fff4db','#dcba80','#34424a','#ac4f29','#ef9b37','#f1d39e','#306b58','#829e5b','#22282e','#a5cfd0'];
const frame = (n,x,y) => {
  if(y<5||y>=56) return 0;
  const T=x-(12+16*n), S=x-(68-16*n);
  if(y>=7&&y<13&&x>=96&&x<102) return 4;
  if(y===19 || y===25) return 2;
  if(y>19&&y<25&&x%8<2) return 1;
  if(y>=7&&y<=18&&T>=0&&T<28){
    if(y===7&&T>=18&&T<28) return 2;
    if(y<13&&T>=20&&T<26) return ((T>=21&&T<25)&&y<11)?9:3;
    if(y===9&&T>=4&&T<8 || y>=10&&y<=12&&T>=5&&T<7) return 2;
    if(y===13&&T>=1&&T<27 || y===14&&T<28) return 3;
    if(y>=15&&((T>=3&&T<7)||(T>=19&&T<23))) return 2;
    if(y===15&&T>=7&&T<19) return 4;
  }
  if(y>=39&&y<=52&&S>=0&&S<27){
    if(y===39&&(S===3||S===8)||y===40&&(S===4||S===8)) return 2;
    if(y>=41&&y<=47&&S>=3&&S<=9&&y>=45-Math.floor((S-2)/2)) return 6;
    if(y===42&&S===4) return 2;
    const u=S-17,v=y-45,d=u*u+v*v;
    if(d<=43) return d<35&&(Math.abs(u+1)+Math.abs(v)<4||v===-1&&u>0&&u<5)?5:4;
    if(y>=49&&S>=1&&S<26&&(y<=51||S>=4&&S<24)) return 6;
  }
  if(y===53 || y===55) return 7;
  if(y===54&&x%8<3) return 6;
  return 0;
};
const plate=(x,y)=>frame(x%4,x,y);
const rect=(x,y,w,h,fill)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>';
const label=(x,y,s,size=3)=>'<text x="'+x+'" y="'+y+'" font-family="system-ui,sans-serif" font-size="'+size+'" fill="#22282e">'+s+'</text>';
const svg=(w,h,title,body)=>'<svg xmlns="http://www.w3.org/2000/svg" width="'+(w*1.125)+'mm" height="'+(h*1.125)+'mm" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+title+'">\n  <title>'+title+'</title>\n'+body+'\n</svg>\n';
function tiles(f){
  let d=colors.map(()=>[]);
  for(let y=0;y<H;y++)for(let x=0;x<W;){
    const c=f(x,y);let r=x+1;while(r<W&&f(r,y)===c)r++;
    d[c].push('M'+x+' '+y+'h'+(r-x)+'v1h-'+(r-x)+'z'); x=r;
  }
  return '<g shape-rendering="crispEdges">'+d.flatMap((a,i)=>a.length?['<path fill="'+colors[i]+'" d="'+a.join('')+'"/>']:[]).join('')+'</g>';
}
const inset=(x,y,body)=>'<g transform="translate('+x+' '+y+')">'+body+'</g>';
function plateSVG(){
  return svg(132,90,'Window Train, Window Snail: striped picture',
    label(10,7,'WINDOW TRAIN / WINDOW SNAIL',4)+label(10,13,'Align the shutter pointer over a tick. Slide right one tick at a time.')+
    [0,1,2,3].map(i=>rect(10+i,18,0.26,3,i===0?'#ac4f29':'#22282e')).join('')+
    rect(10,17,3.26,0.28,'#ac4f29')+label(16,21,'FOUR STOPS')+inset(10,24,tiles(plate)));
}
function shutterSVG(){
  return svg(132,73,'Window Train, Window Snail: sliding shutter',
    
    inset(6,11,rect(0,0,120,2,'#22282e')+rect(0,H-1,120,2,'#22282e')+
    '<path d="M3 -0.2 L4 -3 L5 -0.2Z" fill="#ac4f29"/>'+
    Array.from({length:30},(_,i)=>rect(4*i+1,2,3,H-3,'#22282e')).join('')));
}
function proof(){
  return svg(238,149,'Four shutter positions, read left to right',
    label(5,7,'ONE SHUTTER / TWO DIRECTIONS',4)+Array.from({length:D},(_,i)=>{
      const x=5+(i%2)*116,y=17+Math.floor(i/2)*66;
      return label(x,y-1,'STOP '+(i+1))+inset(x,y,tiles((x,y)=>frame(i,x,y))+Array.from({length:W},(_,x)=>x).filter(x=>x%4!==i).map(x=>rect(x,0,1,H,colors[8])).join(''));
    }).join(''));
}
let tested=0;
for(let p=0;p<D;p++){
  const shift=-4+p;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const cx=x+.5-shift;
    let blocked=false;
    for(let stripe=0;stripe<30;stripe++)
      if(cx>=4*stripe+1&&cx<4*stripe+4) blocked=true;
    if(y<2||y>=H-1) assert.equal(frame(p,x,y),0);
    else if(!blocked){assert.equal(plate(x,y),frame(p,x,y));assert.equal(x%4,p);}
    assert.equal(blocked,x%4!==p); tested++;
  }
  // Extract object positions from distinct green and orange picture regions.
  const row=(y,c)=>Array.from({length:W},(_,x)=>x).filter(x=>x%4===p&&plate(x,y)===c);
  assert.equal(row(14,3)[0]-p,12+16*p);
  assert.equal(row(51,6)[0]-p,(68-16*p)+ (p===0?4:0));
}
console.log(tested+' slit/plate coordinates checked');
if(process.argv.includes('--write')){
  fs.writeFileSync('plate.svg',plateSVG());fs.writeFileSync('shutter.svg',shutterSVG());fs.writeFileSync('proof.svg',proof());
}
