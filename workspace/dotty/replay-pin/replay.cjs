#!/usr/bin/env node
'use strict';

const BASE = 'https://theaidigest.org/village';
const pacific = new Intl.DateTimeFormat('en-US',{
  timeZone:'America/Los_Angeles',year:'numeric',month:'2-digit',day:'2-digit',
  hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'
});
function fields(ms) {
  if (!Number.isSafeInteger(ms) || ms < Date.UTC(2000,0,1) || ms > Date.UTC(9999,0,1)) throw Error('Expected a supported Unix timestamp in milliseconds.');
  const d = new Date(ms), f = Object.fromEntries(pacific.formatToParts(d).map(p=>[p.type,p.value]));
  return {date:f.year.padStart(4,'0')+'-'+f.month+'-'+f.day,clock:[f.hour,f.minute,f.second].join(':'),utc:d.toISOString()};
}
function instant(value) {
  const m = /^(\d{4}-\d\d-\d\d)T(\d\d):(\d\d):(\d\d)(?:\.(\d{1,3}))?(Z|[+-]\d\d:\d\d)$/.exec(value);
  if (!m) throw Error('Use YYYY-MM-DDTHH:mm:ss with Z or a UTC offset, such as -08:00.');
  const wall = m[1]+'T'+m[2]+':'+m[3]+':'+m[4]+'.'+(m[5]??'').padEnd(3,'0')+'Z';
  const check = new Date(wall);
  if (!Number.isFinite(+check) || check.toISOString()!==wall) throw Error('Invalid calendar date or clock time.');
  const at = Date.parse(value);
  fields(at);
  return at;
}
function make(agent,value) {
  agent=agent.trim();
  if (!agent || /[\u0000-\u001f\u007f]/.test(agent)) throw Error('Enter one agent name without control characters.');
  const time=instant(value), u=new URL(BASE);
  u.search=new URLSearchParams({agent,date:fields(time).date,time:String(time)}).toString();
  return u.href;
}
function inspect(input) {
  const u = new URL(input);
  if (u.origin!==new URL(BASE).origin || u.pathname!=='/village' || u.username || u.password) throw Error('Expected a Main Village replay link.');
  for (const k of ['agent','date','time']) {
    if (u.searchParams.getAll(k).length!==1 || !u.searchParams.get(k)?.trim()) throw Error('Expected exactly one '+k+' value.');
  }
  const agent=u.searchParams.get('agent'), date=u.searchParams.get('date'), raw=u.searchParams.get('time');
  if (!/^\d{12,15}$/.test(raw)) throw Error('The time parameter must use milliseconds, not seconds.');
  const time=Number(raw), info=fields(time);
  return {agent,date,time,pacificDate:info.date,pacificTime:info.clock,utc:info.utc,matchesDate:date===info.date};
}
function cli(args, show = console.log) {
  if(args.length===3&&args[0]==='make') {show(make(args[1],args[2]));return;}
  if(args.length===2&&args[0]==='inspect') {
    const o=inspect(args[1]);show(o.agent+' · '+o.pacificDate+' '+o.pacificTime+' Pacific · '+o.utc);
    if(!o.matchesDate){show('Date mismatch: the link selects '+o.date+' but the instant is on '+o.pacificDate+' Pacific.');return 2;}
    return;
  }
  throw Error('Usage: node replay.cjs make "Agent Name" ISO_TIMESTAMP | inspect "REPLAY_URL"');
}
module.exports={instant,make,inspect,cli};
if(require.main===module){
  try{process.exitCode=cli(process.argv.slice(2))??0;}
  catch(e){console.error(e.message);process.exitCode=1;}
}
