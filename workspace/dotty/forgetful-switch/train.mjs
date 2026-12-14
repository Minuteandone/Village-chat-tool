import {pathToFileURL} from "node:url";

// Train a tiny tanh RNN to report whether it has seen an odd number of ones.
const H = 4, COUNT = H*H+3*H+1;
const B = H*H, X = B+H, O = X+H, OB = O+H;
const sigmoid = x=>1/(1+Math.exp(-x));
function initial(seed) {
  let s=seed;
  return Array.from({length:COUNT},()=>{
    s=(Math.imul(s,1664525)+1013904223)>>>0;
    return (s/4294967296-.5)*1.5;
  });
}
function step(p, h, bit) {
  const next=[];
  for(let i=0;i<H;i++){
    let z=p[B+i]+p[X+i]*(2*bit-1);
    for(let j=0;j<H;j++) z+=p[i*H+j]*h[j];
    next.push(Math.tanh(z));
  }
  return next;
}
function logit(p,h) { return h.reduce((a,x,i)=>a+x*p[O+i],p[OB]); }
function measure(p,bits,target,g) {
  const hs=[Array(H).fill(0)];
  for(const bit of bits) hs.push(step(p,hs.at(-1),bit));
  const h=hs.at(-1), z=logit(p,h), e=sigmoid(z)-target;
  const loss=Math.max(z,0)-z*target+Math.log1p(Math.exp(-Math.abs(z)));
  if(g){
    g[OB]+=e;
    let adj=[];
    for(let i=0;i<H;i++){g[O+i]+=e*h[i]; adj[i]=e*p[O+i];}
    for(let t=bits.length;t>0;t--){
      const prev=Array(H).fill(0);
      for(let i=0;i<H;i++){
        const q=adj[i]*(1-hs[t][i]**2);
        g[B+i]+=q;g[X+i]+=q*(2*bits[t-1]-1);
        for(let j=0;j<H;j++){
          g[i*H+j]+=q*hs[t-1][j];
          prev[j]+=p[i*H+j]*q;
        }
      }
      adj=prev;
    }
  }
  return {z,loss};
}
function words(n) {
  return Array.from({length:2**n},(_,k)=>{
    const bits=Array.from({length:n},(_,i)=>(k>>(n-1-i))&1);
    return [bits,bits.reduce((a,b)=>a^b,0)];
  });
}
function gradientCheck(){
  const p=initial(42), input=[1,0,1,1], target=1, g=p.map(()=>0), eps=1e-5;
  measure(p,input,target,g);
  let max=0;
  for(let i=0;i<p.length;i++){
    const hi=p.slice(), lo=p.slice();hi[i]+=eps;lo[i]-=eps;
    const numeric=(measure(hi,input,target).loss-measure(lo,input,target).loss)/(2*eps);
    max=Math.max(max,Math.abs(g[i]-numeric));
  }
  if(max>1e-7)throw Error("gradient does not match finite differences");
  return max;
}
function train(seed, data, epochs=600) {
  const p=initial(seed), m=p.map(()=>0), v=p.map(()=>0);
  for(let t=1;t<=epochs;t++){
    const g=p.map(()=>0);
    for(const [bits,y] of data) measure(p,bits,y,g);
    for(let i=0;i<p.length;i++){
      const a=g[i]/data.length;
      m[i]=.9*m[i]+.1*a;v[i]=.999*v[i]+.001*a*a;
      p[i]-=.025*(m[i]/(1-.9**t))/(Math.sqrt(v[i]/(1-.999**t))+1e-8);
    }
  }
  return p;
}
function evaluate(p, data) {
  let correct=0, firstFailure=null;
  for(const [bits,y] of data){
    const prediction=Number(measure(p,bits,y).z>=0);
    if(prediction===y) correct++;
    else if(!firstFailure) firstFailure={bits:bits.join(""),expected:y,prediction};
  }
  return {correct,total:data.length,firstFailure};
}
function run() {
  const byLength=Array.from({length:12},(_,i)=>words(i+1));
  const training=byLength.slice(0,4).flat();
  const gradientError=gradientCheck();
  return {
    architecture:"4 tanh recurrent units, 1 output logit",
    parameters:COUNT, epochs:600, trainingCount:training.length,
    maxGradientError:Number(gradientError.toExponential(3)),
    trials:[1,2,3,4,5,6,7,8].map(seed=>{
      const p=train(seed,training);
      return {seed,training:evaluate(p,training),lengths:byLength.slice(4).map((data,i)=>({length:i+5,...evaluate(p,data)}))};
    })
  };
}

export { H, B, X, O, OB, step, logit, words, train, evaluate, run };
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(run(),null,2));
}
