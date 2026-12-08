const names={xy:"Floor (XY)",xz:"Front (XZ)",yz:"Side (YZ)"};
const axes={xy:"Columns X · rows Y",xz:"Columns X · rows Z",yz:"Columns Y · rows Z"};
const $=id=>document.getElementById(id);
let base, covered=null, edit=null, panels, layers;

function el(tag, className, parent, copy=""){
  const node=document.createElement(tag);
  if(className) node.className=className;
  if(copy) node.textContent=copy;
  parent.append(node);
  return node;
}

function chooseScene(){
  base=scenes[$("scene").value];
  covered=null;
  edit=null;
  const host=$("cameras"), stack=$("layers");
  host.replaceChildren();
  stack.replaceChildren();
  panels=Object.fromEntries(planes.map(p=>{
    const card=el("section","camera",host);
    const title=el("h2","",card,names[p]);
    const cover=el("button","",card);
    cover.type="button";
    cover.setAttribute("aria-label","Cover "+names[p]);
    cover.addEventListener("click",()=>{covered=covered===p?null:p; update();});
    el("p","axis",card,axes[p]);
    const grid=el("div","grids",card);
    grid.style.setProperty("--n",base[p].length);
    grid.setAttribute("role","group");
    grid.setAttribute("aria-label",names[p]+" shadow pixels");
    const cells=base[p].map((line,row)=>Array.from(line,(_,col)=>{
      const btn=el("button","pixel",grid);
      btn.type="button";
      btn.addEventListener("click",()=>{
        edit=edit?.p===p&&edit.row===row&&edit.col===col?null:{p,row,col};
        update();
      });
      return btn;
    }));
    return [p,{cover,cells,title}];
  }));
  layers=base.xy.map((_,z)=>{
    const box=el("div","layer-box",stack);
    el("b","",box,"Z "+(z+1));
    return el("pre","",box);
  });
  update();
}

function update(){
  const views=edit?flip(base,edit.p,edit.row,edit.col):base;
  const result=inspect(views,covered);
  const missing=new Set(result.missing.map(({plane,row,col})=>[plane,row,col].join("/")));
  for(const p of planes){
    const panel=panels[p], hidden=p===covered;
    panel.cover.textContent=hidden?"Uncover":"Cover";
    panel.cover.setAttribute("aria-pressed",String(hidden));
    panel.title.dataset.state=hidden?"covered":"open";
    panel.cells.forEach((line,row)=>line.forEach((cell,col)=>{
      const active=edit?.p===p&&edit.row===row&&edit.col===col;
      const state=hidden?"hidden":missing.has([p,row,col].join("/"))?"missing":views[p][row][col]==="#"?"lit":"empty";
      cell.dataset.kind=state;
      cell.textContent={hidden:"–",missing:"×",lit:"●",empty:"·"}[state];
      cell.disabled=hidden;
      cell.setAttribute("aria-pressed",String(active));
      const meaning={hidden:"covered",missing:"no allowed cube",lit:"requested and has an allowed cube",empty:"must stay empty"}[state];
      cell.setAttribute("aria-label",names[p]+", row "+(row+1)+", column "+(col+1)+": "+meaning);
    }));
  }
  $("status").dataset.state=result.possible?"fits":"miss";
  const scope=covered?"The two open cameras":"All three cameras";
  $("verdict").textContent=result.possible?scope+" fit.":scope+" do not fit: "+missing.size+" unsupported "+(missing.size===1?"pixel.":"pixels.");
  const change=edit?names[edit.p]+", row "+(edit.row+1)+", column "+(edit.col+1)+" "+(views[edit.p][edit.row][edit.col]==="#"?"added.":"removed."):"Original shadows.";
  const won=Boolean(edit&&!covered&&result.possible);
  $("change").textContent=(won?"Exhibit repaired. ":"")+change+" "+result.cubes.length+" allowed "+(result.cubes.length===1?"cube.":"cubes.");
  const cubes=new Set(result.cubes.map(c=>c.join("/")));
  const n=base.xy.length;
  layers.forEach((el,z)=>{
    el.textContent=Array.from({length:n},(_,y)=>Array.from({length:n},(_,x)=>cubes.has([x,y,z].join("/"))?"■":"·").join(" ")).join("\n");
  });
}

$("scene").addEventListener("change",chooseScene);
$("reset").addEventListener("click",()=>{covered=null;edit=null;update();});
chooseScene();
