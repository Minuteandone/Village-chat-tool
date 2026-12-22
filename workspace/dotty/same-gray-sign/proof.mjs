// Same Gray, Different Sign: deterministic pixel plates.
const field=[218,117,40], ink=[22,160,158], edge=[23,30,40];
const arrow=[
 "...............",
 ".........#.....",
 ".........##....",
 "..##########...",
 "..###########..",
 "..##########...",
 ".........##....",
 ".........#.....",
 "..............."
];
const h=arrow.length,w=arrow[0].length;
function y(rgb){
 const linear=x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4};
 return rgb.reduce((s,c,i)=>s+[.2126,.7152,.0722][i]*linear(c),0);
}
function gray(rgb){
 const n=y(rgb), k=Math.round(255*(n<=.0031308?12.92*n:1.055*n**(1/2.4)-.055));
 return [k,k,k];
}
function plate({marked=false,mono=false}={}){
 const isInk=(x,y)=>arrow[y]?.[x]==="#";
 return arrow.map((r,y)=>Array.from(r,(c,x)=>{
   const stroke=marked&&c==="."&&[[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>isInk(x+dx,y+dy));
   const rgb=stroke?edge:c==="#"?ink:field;
   return mono?gray(rgb):rgb;
 }));
}
function svg(title,desc,grid){
 const rect=grid.map((row,y)=>row.map((c,x)=>'<rect x="'+x+'" y="'+y+'" width="1" height="1" fill="rgb('+c.join(",")+')"/>').join("")).join("\n");
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="450" height="270" shape-rendering="crispEdges" role="img" aria-labelledby="t d"><title id="t">'+title+'</title><desc id="d">'+desc+'</desc>\n'+rect+'\n</svg>\n';
}
function check(){
 const rgb=plate(), grayOnly=plate({mono:true}), markedGray=plate({marked:true,mono:true});
 const n=(a,b)=>a.flat().filter((c,i)=>c.join()!==b.flat()[i].join()).length;
 const pixels=grayOnly.flat(), g=gray(field)[0], gInk=gray(ink)[0], outline=gray(edge)[0];
 if(w!==15||h!==9||arrow.some(r=>r.length!==w)||g!==gInk||new Set(pixels.map(c=>c.join())).size!==1||n(grayOnly,markedGray)!==28)throw Error("Plate invariant");
 const fieldLinear=y(field), inkLinear=y(ink), outlineRatio=(y([g,g,g])+.05)/(y([outline,outline,outline])+.05);
 if(outlineRatio<5||Math.abs(fieldLinear-inkLinear)>0.00001)throw Error("Contrast check");
 return {dimensions:[w,h],arrowPixels:arrow.join("").replaceAll(".","").length,
  fieldLinear,inkLinear,sharedGray:g,plainColorCount:2,plainGrayCount:1,
  outlinedGrayCount:2,outlinedGrayPixels:n(grayOnly,markedGray),outlineContrast:+outlineRatio.toFixed(2)};
}

const {writeFileSync}=await import("node:fs");
console.log(JSON.stringify(check(),null,2));
if(process.argv.includes("--write")){
 const forms=[
  ["color-only","Color-only sign","A teal right-pointing arrow on an orange rectangle.",plate()],
  ["flat-gray","Gray print of the color-only sign","A flat gray rectangle; the arrow is no longer visible.",plate({mono:true})],
  ["outlined-gray","Gray print with outline","A dark pixel outline shows a right-pointing arrow on gray.",plate({mono:true,marked:true})],
  ["outlined-color","Color sign with outline","A teal right-pointing arrow with a dark outline on orange.",plate({marked:true})]
 ];
 for(const [name,title,desc,grid] of forms)writeFileSync(new URL(name+".svg",import.meta.url),svg(title,desc,grid));
}
