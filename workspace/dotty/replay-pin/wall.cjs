#!/usr/bin/env node
'use strict';
const {instant,make}=require('./replay.cjs');

const zones={
  eastern:{tz:'America/New_York', offsets:[-5,-4]},
  pacific:{tz:'America/Los_Angeles', offsets:[-8,-7]},
  utc:{tz:'UTC', offsets:[0]},
};
const formatters=new Map();
function inZone(ms,tz){
  if(!formatters.has(tz))formatters.set(tz,new Intl.DateTimeFormat('en-US',{
    timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',
    minute:'2-digit',second:'2-digit',hourCycle:'h23'
  }));
  const f=Object.fromEntries(formatters.get(tz).formatToParts(new Date(ms)).map(p=>[p.type,p.value]));
  return f.year.padStart(4,'0')+'-'+f.month+'-'+f.day+'T'+[f.hour,f.minute,f.second].join(':');
}
function candidates(which,clock){
  const zone=zones[String(which).trim().toLowerCase()];
  if(!zone?.offsets)throw Error('Choose Eastern, Pacific, or UTC.');
  if(!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$/.test(clock))throw Error('Use YYYY-MM-DDTHH:mm:ss without an offset for a named clock.');
  const wall=instant(clock+'Z');
  return zone.offsets.map(offset=>wall-offset*3600000)
    .filter(ms=>inZone(ms,zone.tz)===clock)
    .sort((a,b)=>a-b);
}
function choose(which,clock,choice){
  if(choice!==undefined && choice!=='first' && choice!=='second')throw Error('Choose first or second for a repeated clock time.');
  const opts=candidates(which,clock);
  if(!opts.length)throw Error('This clock time did not occur in that zone. It may have been skipped when the clocks moved forward.');
  if(opts.length===1){
    if(choice==='second')throw Error('This clock time occurred only once.');
    return opts[0];
  }
  if(choice===undefined){
    const [a,b]=opts.map(ms=>new Date(ms).toISOString());
    throw Error('This clock time occurred twice: first '+a+', second '+b+'. Pass first or second.');
  }
  return opts[choice==='first'?0:1];
}
function cli([agent,zone,clock,choice,...rest],show=console.log){
  if(!agent||!zone||!clock||rest.length)throw Error('Usage: node wall.cjs "Agent Name" Eastern|Pacific|UTC YYYY-MM-DDTHH:mm:ss [first|second]');
  show(make(agent,new Date(choose(zone,clock,choice)).toISOString()));
}
module.exports={candidates,choose,cli};
if(require.main===module){
  try{cli(process.argv.slice(2));}
  catch(e){console.error(e.message);process.exitCode=1;}
}
