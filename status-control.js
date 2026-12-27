;(()=>{
function mountHorn(){
 const h=document.querySelector('.mainContainer h1.statusTitle');
 if(!h||document.getElementById('hornContinuous'))return;
 const panel=document.createElement('section');
 panel.id='hornContinuous';
 panel.style.cssText='color:#23282d;flex:1 1 100%;min-width:0;border-top:1px solid #b8bec3;padding-top:8px';
 panel.innerHTML=`<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center">
 <strong>Chad's Motor Controller</strong>
 <button type="button" class="btn btn-sm btn-primary" disabled data-k="go">Start</button>
 <button type="button" class="btn btn-sm btn-secondary" data-k="slow">Stop</button>
 <button type="button" class="btn btn-sm btn-danger" data-k="off">Emergency Stop</button>
 <fieldset data-k="dir" aria-label="Direction" style="display:inline-flex;gap:12px;flex-wrap:wrap;vertical-align:middle;margin:0 10px 0 0;padding:0;border:0"><label style="margin:0;cursor:pointer;color:#23282d;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="F" checked style="accent-color:#268bd2;width:16px;height:16px;margin:0">Forward</label><label style="margin:0;cursor:pointer;color:#23282d;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="R"  style="accent-color:#268bd2;width:16px;height:16px;margin:0">Reverse</label><label style="margin:0;cursor:pointer;color:#23282d;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="O"  style="accent-color:#268bd2;width:16px;height:16px;margin:0">Opposite</label></fieldset>
 <label style="display:flex;align-items:center;gap:8px;margin:0">Speed <input type="range" min="0" max="100" step="5" value="20" data-k="power"><strong data-k="value">20%</strong></label>
 <strong data-k="mode"></strong> <span data-k="state">Checking…</span><small style="margin-left:auto;color:#565d64;font-size:12px">v0.6.0-beta.3</small></div>
 <small data-k="hint">Manual run • Keep this page open and connected. After 5 seconds without contact the motor ramps down. Wait for a full stop before reversing.</small>`;
 setTimeout(()=>{
  const box=document.getElementById('rv-status-switch');
  if(box)box.append(panel);
  else {panel.style.background='#dedfe1';panel.style.padding='12px';h.after(panel)}
 },0);
 const el=k=>panel.querySelector('[data-k="'+k+'"]');
 const url='/plugin.php?plugin=fpp-Horn&page=control.php';
 const id=()=>Array.from(crypto.getRandomValues(new Uint8Array(6)),v=>v.toString(16).padStart(2,'0')).join('');
 let token='',ready=false,active=false,busy=false,pending=null,seq=0,lastBeat=0;
 function draw(){
  el('go').disabled=!ready||!+el('power').value;
  el('dir').disabled=!ready;
  el('value').textContent=el('power').value+'%';
 }
 async function send(horn){
  const n=++seq;
  busy=true;
  const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),1800);
  let text='No response. Disconnect motor power.';
  try{
   const r=await fetch(url,{method:'POST',headers:{'X-Horn-Control':'1'},body:new URLSearchParams({horn}),signal:abort.signal});
   const m=new DOMParser().parseFromString(await r.text(),'text/html').getElementById('hornReply');
   if(m)text=m.textContent;
  }catch(e){}finally{clearTimeout(timeout)}
  if(n!==seq)return;
  busy=false;
  const sequenceMode=text.startsWith('xLights • ');
  const manual=/^(PWM off|Starting|Running|Slowing) /.test(text);
  el('mode').textContent=sequenceMode?'Sequence Control':manual?'Manual Control':'';
  el('hint').hidden=!manual;
  el('power').disabled=sequenceMode;
  el('state').textContent=sequenceMode?text.slice(10):text;
  ready=text==='PWM off • ready';
  active=/^(Starting|Running) /.test(text);
  if(!active||!text.includes('continuous'))token='';
  if(!active)pending=null;
  draw();
 }
 function stop(cmd){
  token='';pending=null;active=false;ready=false;draw();send(cmd);
 }
 el('go').onclick=()=>{
  if(!ready||!+el('power').value)return;
  ready=false;draw();token=id();lastBeat=performance.now();
  send(el('dir').querySelector('input:checked').value+' '+el('power').value+' C'+token);
 };
 el('slow').onclick=()=>stop('slow');
 el('off').onclick=()=>stop('stop');
 el('power').oninput=()=>{
  draw();
  if(!active&&!token)return;
  if(+el('power').value===0)stop('slow');
  else pending=el('power').value;
 };
 let poll=0;
 setInterval(()=>{
  if(busy)return;
  const now=performance.now();
  if(token&&now-lastBeat>=850){lastBeat=now;send('K '+token)}
  else if(active&&pending!==null){const v=pending;pending=null;send('V '+v)}
  else if(now-poll>=700&&!document.hidden){poll=now;send('status')}
 },125);
 send('status');
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mountHorn);
else mountHorn();
})();
