// The page: plain HTML and JavaScript, nothing loaded from elsewhere (the bench may have no Internet).
#pragma once

#include <Arduino.h>

static const char PAGE[] PROGMEM = R"PAGE(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Board test</title><link rel="icon" href="data:,">
<style>
:root{color-scheme:light dark;--line:#8886;--bad:#d33;--good:#2a8a4a}
body{font:15px/1.4 system-ui,sans-serif;margin:0 auto;max-width:900px;padding:0 10px 40px}
#bar{position:sticky;top:0;background:Canvas;border-bottom:2px solid var(--line);padding:8px 0;z-index:1;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
#bar span{flex:1 1 150px}
button{font:inherit;padding:8px 12px;border:1px solid var(--line);border-radius:6px;cursor:pointer}
button:disabled{opacity:.4;cursor:default}
#off{background:var(--bad);color:#fff;font-weight:700;font-size:20px;padding:12px 26px;border:0}
.armed{background:#e90;color:#000}
h1{font-size:20px;margin:12px 0 4px}h2{font-size:17px;margin:22px 0 6px;border-bottom:1px solid var(--line)}
table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:3px 6px;border-bottom:1px solid var(--line);vertical-align:top}
.wide{overflow-x:auto}input[type=number]{width:75px;font:inherit}
.bad{color:var(--bad);font-weight:600}.good{color:var(--good);font-weight:600}
.on{background:#e90;color:#000}
pre,textarea{font:12px/1.35 ui-monospace,Consolas,monospace;width:100%;box-sizing:border-box}
pre{max-height:320px;overflow:auto;white-space:pre-wrap;border:1px solid var(--line);padding:6px;margin:0}
small{opacity:.75}
</style></head><body>
<div id="bar"><button id="off" onclick="allOff()">ALL OFF</button>
<button id="arm" onclick="arm()">Arm outputs</button><button id="disarm" onclick="post('/disarm')">Disarm</button><span id="status">connecting...</span></div>
<h1>Coffee board test</h1><div id="head" class="wide"></div><p id="message" class="bad"></p>
<h2>Rails &amp; ADC</h2><div id="adc" class="wide"></div>
<h2>Inputs</h2><div id="inputs" class="wide"></div><button onclick="post('/reset?what=inputs')">Reset counters</button>
<h2>Outputs</h2><p><small>Arm first. One pulse per press, one SSR at a time. The board switches it off by itself.</small></p>
<div id="outputs" class="wide"></div>
<p><label><input type="checkbox" id="notemp"> No PT100 on the bench: allow the boiler pulse without a temperature</label></p>
<h2>Temperature</h2><div id="rtd" class="wide"></div>
<h2>Flow</h2><div id="flow" class="wide"></div><button onclick="post('/reset?what=flow')">Reset counters</button>
<h2>Encoder</h2><div id="encoder" class="wide"></div><button onclick="post('/reset?what=encoder')">Reset counters</button>
<h2>Level</h2><div id="level" class="wide"></div>
<h2>Display</h2><div id="display"></div><p id="patterns"></p>
<p><label>Backlight <input type="range" id="light" min="0" max="100" step="5" value="80" onchange="post('/display?light='+this.value)"></label></p>
<h2>I2C scan</h2><div id="scan" class="wide"></div><button onclick="post('/scan')">Scan the bus</button>
<h2>Dimmer</h2><div id="dimmer" class="wide"></div><div id="dimmerout" class="wide"></div>
<h2>Log</h2><pre id="log"></pre>
<p><button onclick="report()">Copy report</button> <span id="copied"></span></p><textarea id="report" rows="10" hidden></textarea>
<script>
const $=id=>document.getElementById(id);
let S=null,token=0,logN=0,logLines=[],built=false,lastUptime=0,fails=0;
const EXPECTED={0x48:'ADS1115 (U5)',0x50:'DimmerLink (J9)',0x58:'AW9523 (U4)'};
const hex=n=>'0x'+n.toString(16).toUpperCase().padStart(2,'0');
const v=(x,u='')=>x===null||x===undefined?'--':x+(u?' '+u:'');
const time=ms=>{const s=Math.floor(ms/1000);return Math.floor(s/3600)+':'+String(Math.floor(s/60)%60).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const say=t=>{$('message').textContent=t};
async function ask(url,method,ms){const c=new AbortController(),k=setTimeout(()=>c.abort(),ms);
 try{const r=await fetch(url,{method,signal:c.signal,cache:'no-store'});return await r.json()}finally{clearTimeout(k)}}
async function post(url){try{const r=await ask(url,'POST',2000);say(r.ok?'':'Refused: '+r.error);return r}catch(e){say('No answer from the board');return{ok:false}}}
async function arm(){const r=await post('/arm');if(r.ok)token=r.token}
async function allOff(){token=0;for(let i=0;i<3;i++){const r=await post('/alloff');if(r.ok)return}say('ALL OFF not confirmed: the board switches off by itself 1 s after the last sign of life of this page')}
function pulse(k){const level=k=='dimmer'?'&level='+$('lv').value:'';const nt=k=='boiler'&&$('notemp').checked?'&notemp=1':'';
 post('/out?o='+k+'&ms='+$('ms_'+k).value+level+nt+'&t='+token)}
addEventListener('pagehide',()=>{if(token)navigator.sendBeacon('/alloff')});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&token){navigator.sendBeacon('/alloff');token=0}});

// Every section is a table of text cells [cells, class]: the page and the report show the same thing
function rows(){const s=S,t={};
 t.head=[['Firmware',s.build],['Uptime',time(s.uptime)],['Reset reason',s.reset],['Free heap',s.heap+' bytes'],
  ['Wi-Fi',s.mode+' '+s.ip+(s.rssi?', '+s.rssi+' dBm':'')],['Loop time max',s.loop+' ms']];
 t.adc=[['Input','Raw','V at pin','V before divider','Divider']].concat(s.adc.ch.map(c=>s.adc.present?[c.name,c.raw,v(c.pin),v(c.volts),v(c.divider)]:[c.name,'absent','','','']),
  [['Pressure',s.adc.bar===null?s.adc.pressure:s.adc.bar+' bar','ratio '+v(s.adc.ratio),'',''],['3V3P',s.rail?'present':'ABSENT (seen on SDA / SCL)','','',''],['XIAO chip temperature',v(s.chip,'C'),'','','']]);
 t.inputs=[['Input','At','Level','Meaning','Changes']].concat(s.inputs.map(i=>[i.name,i.at,v(i.level),i.text,i.name=='AW9523 INT'?s.int.count+' falling':v(i.changes)]));
 t.outputs=[['Output','At','State','Pin level','Available']].concat(s.outputs.map(o=>[o.name,o.at,o.on?'ON, '+o.left+' ms left':'off',v(o.pad),o.available?'yes':'no']));
 const r=s.rtd;t.rtd=r.present?[['RTD raw',r.raw],['Resistance',v(r.ohms,'ohm')],['Temperature',v(r.celsius,'C')],['Fault bits',hex(r.bits)+' '+(r.faults.join(', ')||'none')],['Setting',r.wires+' wires, Rref '+r.rref+' ohm']]:[['MAX31865','absent']];
 t.flow=[['Sensor','Pulses','Frequency','Volume','Flow','Level']].concat(s.flow.map(f=>[f.name,f.pulses,v(f.hz,'Hz'),v(f.ml,'ml'),v(f.mls,'ml/s'),v(f.level)]));
 const e=s.encoder;t.encoder=e.present?[['Count',e.detents+' detents ('+e.steps+' quarter steps)'],['Direction',e.direction>0?'right':e.direction<0?'left':'--'],['Push',(e.pushed?'PUSHED':'released')+', '+e.pushes+' pushes'],['GA / GB',e.ga+' / '+e.gb],['Missed edges',e.missed]]:[['Encoder','absent (no 3V3P)']];
 t.level=[['State',s.level.text],['Echo time',v(s.level.us,'us')],['Distance',v(s.level.mm,'mm')],['Good / failed',s.level.good+' / '+s.level.failed]];
 t.display=[['Display',s.display.started?'started (cannot be read back: look at it)':'absent (no 3V3P)'],['Pattern',s.display.pattern],['Backlight',s.display.backlight+' %']];
 const f=s.scan.found;t.scan=[['Bus','GPIO 40 / 41 (the only one)'+(s.scan.stuck?', STUCK':'')+(s.scan.busy?', scanning...':'')+(s.scan.count?'':', not scanned yet')],['Transaction errors',s.scan.errors]];
 if(s.scan.count){for(const a in EXPECTED)t.scan.push([hex(+a)+' '+EXPECTED[a],f.includes(+a)?'found':'ABSENT']);for(const a of f)if(!EXPECTED[a])t.scan.push([hex(a),'found, not expected (J10?)'])}
 const d=s.dimmer;t.dimmer=d.present?[['State',d.usable?'ready':'not ready'],['Status',v(d.status)+(d.status===null?'':(d.status&1?' ready':' NOT ready')+(d.status&2?', last operation failed':''))],['Error code',d.error===null?'--':hex(d.error)],['Version',v(d.version)],['Level read / asked',v(d.level)+' / '+d.asked+' %'],['Mains',v(d.hz,'Hz')],['Curve',v([ 'linear','RMS','log'][d.curve]??d.curve)],['Calibrated',v(d.calibrated)]]:[['DimmerLink','absent at 0x50 (it ships in UART mode, see README)']];
 return t}
const HEADED=['adc','inputs','outputs','flow'];
function cls(c){c=String(c);return /absent|FAULT|invalid|STUCK|NOT ready|timeout|failed/i.test(c)&&!/^\d/.test(c)?'bad':/^ON,|PUSHED/.test(c)?'on':/^(found|present|ready|ok)$/.test(c)?'good':''}
function table(id,list){const h=HEADED.includes(id);const t=document.createElement('table');
 list.forEach((r,i)=>{const tr=t.insertRow();r.forEach((c,n)=>{const x=document.createElement(h&&i==0?'th':'td');x.textContent=c;if(n)x.className=cls(c);tr.append(x)})});$(id).replaceChildren(t)}
function control(o){const d=document.createElement('p');d.innerHTML='<b>'+o.name+'</b> hold <input type="number" id="ms_'+o.key+'" min="20" max="'+o.max+'" value="'+o.def+'"> ms (max '+o.max+') '+(o.key=='dimmer'?'level <input type="number" id="lv" min="1" max="100" value="20"> % ':'')+'<button class="go" id="go_'+o.key+'" onclick="pulse(\''+o.key+'\')">Pulse</button>';return d}
function build(){built=true;const box=document.createElement('div');box.id='controls';for(const o of S.outputs)(o.key=='dimmer'?$('dimmerout'):box).append(control(o));$('outputs').after(box);
 for(const p of ['info','red','green','blue','white','black','bars','text','grid']){const b=document.createElement('button');b.textContent=p;b.onclick=()=>post('/display?pattern='+p);$('patterns').append(b,' ')}
 $('light').value=S.display.backlight}
function show(){if(!built)build();const t=rows();for(const k in t)table(k,t[k]);
 const mine=S.armed&&token;$('arm').className=S.armed?'armed':'';$('arm').disabled=!S.rail;$('disarm').disabled=!S.armed;
 $('status').textContent=(S.rail?'':'3V3P absent. ')+(S.armed?(mine?'ARMED, ':'ARMED by another page, ')+Math.ceil(S.armLeft/1000)+' s left':'Disarmed');
 for(const o of S.outputs)$('go_'+o.key).disabled=!(mine&&o.available&&!o.on)}
async function readLog(){const l=await ask('/log?since='+logN,'GET',2000);if(!l.length)return;for(const x of l){logN=x.n;logLines.push('['+time(x.ms)+'.'+String(x.ms%1000).padStart(3,'0')+'] '+x.text)}
 logLines=logLines.slice(-400);const p=$('log');p.textContent=logLines.join('\n');p.scrollTop=p.scrollHeight}
async function poll(){const sent=token;try{S=await ask('/state'+(sent?'?t='+sent:''),'GET',900);fails=0;
  if(S.uptime<lastUptime){logN=0;logLines.push('--- the board restarted ---')}lastUptime=S.uptime;
  if(!S.armed&&sent&&sent===token)token=0;show();if(S.log!==logN)await readLog()}
 catch(e){if(++fails>2){$('status').textContent='NO ANSWER from the board';document.querySelectorAll('.go').forEach(b=>b.disabled=true)}}
 setTimeout(poll,token?200:400)}
function report(){if(!S)return;const t=rows(),names={head:'Board test report, '+new Date().toLocaleString(),adc:'Rails & ADC',inputs:'Inputs',outputs:'Outputs',rtd:'Temperature',flow:'Flow',encoder:'Encoder',level:'Level',display:'Display',scan:'I2C scan',dimmer:'Dimmer'};
 let o='';for(const k in names)o+='== '+names[k]+'\n'+t[k].map(r=>r.join(' | ')).join('\n')+'\n\n';o+='== Log\n'+logLines.join('\n')+'\n';
 // navigator.clipboard does not exist on a plain http page: a text area and the old copy command
 const a=$('report');a.hidden=false;a.value=o;a.focus();a.select();let ok=false;try{ok=document.execCommand('copy')}catch(e){}
 $('copied').textContent=ok?'Copied.':'Select the text below and copy it.'}
poll();
</script></body></html>)PAGE";
