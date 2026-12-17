'use strict';
const LETTERS='ABCDEF';
const SIDES=['Left','Right','Near','Far','Base','Lid'];
function faceSlots(shape){
  if(shape.corners===null)return null;
  const faces=SIDES.map((name,index)=>({name,axis:index>>1,value:index%2,letters:[]}));
  shape.corners.forEach((corners,i)=>{
    const face=faces.find(({axis,value})=>corners.every(v=>v[axis]===value));
    if(!face)throw Error('No cube face for square '+LETTERS[i]);
    face.letters.push(LETTERS[i]);
  });
  return faces;
}
function camera(index){
  if(index!==0&&index!==1)throw Error('Invalid view');
  return index===0?[1,-1,1]:[-1,1,-1];
}
function visibleFaces(faces,view){
  const dir=camera(view);
  return faces.filter(({axis,value})=>value===Number(dir[axis]>0));
}
function project(point,view){
  const [sx,sy,sz]=camera(view);
  const [x,y,z]=point.map(v=>v-.5);
  return [130+67*(sy*x-sx*y),100+33*(sz*sx*x+sz*sy*y-2*z)];
}
function faceCorners(axis,value){
  return [[0,0],[1,0],[1,1],[0,1]].map(pair=>{
    const p=[...pair];p.splice(axis,0,value);return p;
  });
}
