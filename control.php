<?php
if (isset($_SERVER['HTTP_X_HORN_CONTROL']) && $_SERVER['REQUEST_METHOD']==='POST') {
  $cmd=$_POST['horn']??'';
  $reply='Controller unavailable. Check horn-motor service.';
  if (is_string($cmd) && preg_match('/^(status|monitor|arm|K [a-f0-9]{12}|stop|slow|V (0|[1-9][0-9]?|100)|[FRO] ([1-9][0-9]?|100) (1|2|3|6|10|30|C[a-f0-9]{12}))$/D',$cmd)) {
    $sock=@stream_socket_client('unix:///run/horn-motor/control',$errno,$errstr,0.4);
    if ($sock) {
      stream_set_timeout($sock,1);
      fwrite($sock,$cmd."\n");
      $line=fgets($sock);
      if ($line!==false) $reply=trim($line);
      fclose($sock);
    }
  }
  echo '<span id="hornReply">'.htmlspecialchars($reply,ENT_QUOTES,'UTF-8').'</span>';
  return;
}
?>
<section id="hornBench" style="background:#202532;color:white;max-width:620px;padding:22px;border:1px solid #87939d;border-radius:14px">
<h2 style="color:white">Chad's Motor Controller <small>v0.5.0-beta.1</small></h2>
<p>Soft start and stop · MD10C · GPIO18 / GPIO23</p>
<p id="hmState" role="status">Checking controller…</p>
<label>Speed <strong id="hmDuty">20%</strong>
<input style="width:100%" id="hmPower" type="range" min="0" max="100" value="20" step="5"></label>
<p><fieldset id="hmDir" aria-label="Direction" style="display:inline-flex;gap:12px;flex-wrap:wrap;vertical-align:middle;margin:0 10px 0 0;padding:0;border:0"><label style="margin:0;cursor:pointer;color:white;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="F" checked style="accent-color:#268bd2;width:16px;height:16px;margin:0">Forward</label><label style="margin:0;cursor:pointer;color:white;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="R"  style="accent-color:#268bd2;width:16px;height:16px;margin:0">Reverse</label><label style="margin:0;cursor:pointer;color:white;font-size:13px;display:inline-flex;flex-direction:column;gap:3px;align-items:center"><input type="radio" name="hornDirection" value="O"  style="accent-color:#268bd2;width:16px;height:16px;margin:0">Opposite</label></fieldset>
<select id="hmTime" aria-label="Duration"><option value="1">1 second</option><option value="2">2 seconds</option><option value="3">3 seconds</option><option value="6" selected>6 seconds</option><option value="10">10 seconds</option><option value="30">30 seconds</option></select></p><p>Total time includes 2 seconds up and 2 seconds down. For shorter tests, each ramp takes one third of the time.</p>
<p>Secure the unloaded motor. Wait for the shaft to stop before reversing. Keep the power switch within reach.</p>
<button type="button" class="btn btn-primary" id="hmRun" disabled>Start timed test</button>
<button type="button" class="btn btn-secondary" id="hmSlow">Soft stop</button> <button type="button" class="btn btn-danger" id="hmStop">Emergency Stop</button>
<p style="margin-top:16px">Adjust power while running. Zero requests a soft stop. Direction and duration apply to the next test. Status shows the commanded output. There is no speed sensor feedback.</p>
<hr><strong>xLights / FPP input</strong>
<p id="hmMonitor">Checking input…</p>
<p>Raw values in order of speed, direction and immediate stop. Monitor with motor power disconnected. Arming allows incoming channels to move the motor independently of this page. Stop disarms.</p>
<button type="button" class="btn btn-warning" id="hmArm" disabled>Arm sequence input</button>
</section>
<script>
(()=>{
const el=id=>document.getElementById('hm'+id);
let active=false,pending=null,timer=0;
let seq=0,ready=false,busy=false;
function update(){el('Arm').disabled=!ready||busy;el('Duty').textContent=el('Power').value+'%';el('Run').disabled=!ready||busy||+el('Power').value===0}
async function send(horn){
 if(horn==='stop'||horn==='slow'){active=false;pending=null;clearTimeout(timer)}
 const n=++seq; busy=true; if(horn!=='status'){ready=false;update()}
 let text='No response. Switch off motor power.';
 const ctrl=new AbortController(),tm=setTimeout(()=>ctrl.abort(),2000);
 try{
 const r=await fetch(location.href,{method:'POST',headers:{'X-Horn-Control':'1'},body:new URLSearchParams({horn}),signal:ctrl.signal});
 const msg=new DOMParser().parseFromString(await r.text(),'text/html').getElementById('hornReply');
 if(msg)text=msg.textContent
 }catch(e){}finally{clearTimeout(tm)}
 if(n!==seq)return;
 active=/^(Starting|Running) /.test(text);
 if(!active)pending=null;
 el('State').textContent=text;ready=text==='PWM off • ready';busy=false;update()
}
function flush(){
 timer=0;
 if(!active||pending===null)return;
 if(busy){timer=setTimeout(flush,60);return}
 const v=pending;pending=null;send('V '+v);
}
el('Arm').onclick=()=>{if(ready&&!busy&&confirm('Allow sequence data to start the motor? Keep clear and have the physical power cutoff ready.'))send('arm')};
async function monitor(){
 try{
 const r=await fetch(location.href,{method:'POST',headers:{'X-Horn-Control':'1'},body:new URLSearchParams({horn:'monitor'})});
 el('Monitor').textContent=new DOMParser().parseFromString(await r.text(),'text/html').getElementById('hornReply').textContent;
 }catch(e){el('Monitor').textContent='Monitor offline'}
 setTimeout(monitor,800);
}
monitor();
el('Power').oninput=()=>{
 update();
 if(!active)return;
 pending=el('Power').value;
 if(!timer)timer=setTimeout(flush,100);
};
el('Run').onclick=()=>{if(ready&&!busy)send([el('Dir').querySelector('input:checked').value,el('Power').value,el('Time').value].join(' '))};
el('Slow').onclick=()=>send('slow');
el('Stop').onclick=()=>send('stop');
send('status');setInterval(()=>{if(!busy&&!document.hidden)send('status')},400);
})();
</script>
