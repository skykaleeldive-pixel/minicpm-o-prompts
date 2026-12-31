'use strict'
const $=id=>document.getElementById(id), full=()=>$('mode').value==='full_duplex'
const statusLine=text=>$('status').textContent=text
const report=e=>statusLine(e.message||String(e))
let socket,ready=false,pending=false,reply,started,first,firstAudio,slow=0
let context,playUntil=0,micStream,work,queue=[],speaking=false,quiet=0,seq=0
const playing=new Set()
function line(role,text){
 const b=document.createElement('b'),p=document.createElement('p')
 b.textContent=role;p.textContent=text
 $('log').append(b,p);scrollLog();return p
}
function scrollLog(){$('log').scrollTop=$('log').scrollHeight}
async function unlock(){
 context??=new AudioContext({sampleRate:16000})
 await context.resume()
}
function silence(){
 for(const s of playing)s.stop()
 playing.clear();playUntil=0
}
function pcm(data){
 if(!$('voice').checked)return
 const f=new Float32Array(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer)
 if(!f.length)return
 firstAudio??=performance.now()-started
 const buf=context.createBuffer(1,f.length,24000)
 buf.copyToChannel(f,0)
 const s=context.createBufferSource()
 s.buffer=buf;s.connect(context.destination)
 playing.add(s);s.onended=()=>playing.delete(s)
 playUntil=Math.max(context.currentTime,playUntil)
 s.start(playUntil);playUntil+=buf.duration
}
function frame(){
 const sources=[$('display'),$('cam')].filter(v=>v.srcObject&&v.readyState>=2)
 if($('jpeg').hasAttribute('src')&&$('jpeg').naturalWidth)sources.push($('jpeg'))
 if(!sources.length)return
 const canvas=document.createElement('canvas'),g=canvas.getContext('2d')
 const sizes=sources.map(v=>{
  const scale=Math.min(1,(v.id==='display'?1120:480)/(v.videoWidth||v.naturalWidth))
  return [Math.round((v.videoWidth||v.naturalWidth)*scale),Math.round((v.videoHeight||v.naturalHeight)*scale)]
 })
 canvas.width=sizes.reduce((n,[w])=>n+w,0);canvas.height=Math.max(...sizes.map(s=>s[1]))
 let x=0
 sources.forEach((v,i)=>{const [w,h]=sizes[i];g.drawImage(v,x,0,w,h);x+=w})
 return canvas.toDataURL('image/jpeg',.85).split(',')[1]
}
function toggleVideo(button,id,start,stop){
 const b=$(button),v=$(id)
 function off(){
  if(id==='cam'){
   $('native').disabled=false;$('jpeg').removeAttribute('src');$('jpeg').style.display='none'
  }
  v.srcObject?.getTracks().forEach(t=>t.stop());v.srcObject=null
  v.className='';b.textContent=start;b.setAttribute('aria-pressed',false)
 }
 b.onclick=async()=>{
  if(v.srcObject||(id==='cam'&&$('jpeg').hasAttribute('src')))return off()
  if(id==='cam'){
   $('native').disabled=true
   if($('native').checked){
    const img=$('jpeg')
    img.onerror=()=>{if(img.hasAttribute('src')){off();statusLine('Local camera failed. Try browser capture.')}}
    img.style.display='block';img.src='/camera'
    b.textContent=stop;b.setAttribute('aria-pressed',true);return
   }
  }
  try{
   b.disabled=true
   v.srcObject=await (id==='cam'?navigator.mediaDevices.getUserMedia({video:{width:{ideal:640},frameRate:{ideal:15}}}):navigator.mediaDevices.getDisplayMedia({video:true,audio:false}))
   v.srcObject.getVideoTracks()[0].onended=off
   v.className='active';await v.play();b.textContent=stop;b.setAttribute('aria-pressed',true)
  }catch(e){off();report(e)}finally{b.disabled=false}
 }
 return off
}
const cameraOff=toggleVideo('camera','cam','Enable camera','Disable camera')
const shareOff=toggleVideo('share','display','Share screen','Stop sharing')
function encodePCM(samples){
 const bytes=new Uint8Array(Float32Array.from(samples).buffer)
 let str=''
 for(let i=0;i<bytes.length;i+=8192)str+=String.fromCharCode(...bytes.subarray(i,i+8192))
 return btoa(str)
}
function clearAudio(){queue=[];quiet=0;speaking=false}
function disconnect(){
 const old=socket;socket=null;waiting=null;pending=ready=false;clearAudio();silence()
 if(old?.readyState===1)old.send(JSON.stringify({type:'session.close'}))
 old?.close()
}
function connect(){
 if(socket)return
 statusLine('Loading local model…')
 const ws=socket=new WebSocket('ws://127.0.0.1:19095/backend')
 ws.onopen=()=>ws.send(JSON.stringify({type:'session.init',payload:{mode:$('mode').value,use_tts:$('voice').checked}}))
 ws.onclose=()=>{if(socket===ws){disconnect();stopMic();statusLine('Engine disconnected. Check engine.log.')}}
 ws.onmessage=({data})=>{
  if(socket!==ws)return
  const e=JSON.parse(data)
  if(e.type==='session.created'){ready=true;statusLine('Ready');if(waiting){const f=waiting;waiting=null;f()}return}
  if(e.type==='session.closed'||e.type==='error'){
   disconnect();stopMic();statusLine(e.message||e.reason||'Session closed');return
  }
  if(e.kind==='audio')pcm(e.audio)
  if(e.kind==='text'&&e.text){
   first??=performance.now()-started
   reply??=line('MiniCPM','');reply.textContent+=e.text;scrollLog()
  }
  if(e.type!=='response.done'&&!(full()&&e.kind==='listen'))return
  const ms=performance.now()-started
  pending=false
  if(!reply&&e.text)reply=line('MiniCPM',e.text)
  $('metrics').textContent=['Turn '+Math.round(ms)+' ms',first&&'Text '+Math.round(first)+' ms',firstAudio&&'Audio '+Math.round(firstAudio)+' ms',e.metrics?.prefill_ms&&'Prefill '+Math.round(e.metrics.prefill_ms)+' ms'].filter(Boolean).join(' · ')
  statusLine(micStream?'Listening':'Ready')
  if(full()){
   slow=ms>1200?slow+1:0
   if(slow>=2)fallback()
  }
 }
}
function fallback(){
 $('mode').value='turn_based';disconnect();slow=0
 statusLine('Switched to half-duplex due to delay. Please repeat your last turn.')
 if(micStream)connect()
}
let waiting
function send(text='',audio=null){
 if(pending)return
 const image=frame(),voice=$('voice').checked
 let input={input_id:String(++seq),max_slice_nums:full()?1:4}
 if(full()){
  input.audio={source:'base64',format:'pcm_f32le',data:audio}
  if(image)input.video_frames=[image]
 }else{
  const content=[]
  if(image)content.push({type:'image',data:image})
  if(audio)content.push({type:'audio',data:audio},{type:'text',text:'Answer the spoken question in the same language as the speaker. Use English if uncertain.'})
  if(text)content.push({type:'text',text})
  const label=text||'Voice message'
  line('You',label+(image?' · frame attached':''))
  input.messages=[{role:'user',content}]
  Object.assign(input,{streaming:true,tts:{enabled:voice},generation:{max_new_tokens:160}})
 }
 pending=true
 const dispatch=()=>{
  started=performance.now();first=firstAudio=reply=null
  socket.send(JSON.stringify({type:'input.append',input}));statusLine('Processing locally…')
 }
 if(ready)dispatch()
 else{waiting=dispatch;connect()}
}
function capture(samples){
 const rms=Math.sqrt(samples.reduce((s,x)=>s+x*x,0)/samples.length)
 $('level').value=rms
 if(!ready)return
 if(full()){
  queue.push(...samples)
  if(queue.length>=16000&&!pending)send('',encodePCM(queue.splice(0,16000)))
  if(queue.length>32000)fallback()
  return
 }
 if(pending||playing.size){clearAudio();return}
 queue.push(...samples)
 if(rms>.022){speaking=true;quiet=0}else quiet+=samples.length
 if(!speaking&&queue.length>4800)queue.splice(0,queue.length-4800)
 if(speaking&&(quiet>11200||queue.length>=240000)){send('',encodePCM(queue));clearAudio()}
}
function stopMic(){
 work?.disconnect();if(work)work.port.onmessage=null
 micStream?.getTracks().forEach(t=>t.stop());micStream=null
 clearAudio();$('level').value=0;$('mic').textContent='Start microphone';$('mic').setAttribute('aria-pressed',false)
}
$('mic').onclick=async()=>{
 if(micStream){
  if(!full()&&speaking&&!pending)send('',encodePCM(queue))
  stopMic();if(full())disconnect();statusLine('Microphone off');return
 }
 try{
  $('mic').disabled=true;await unlock()
  if(!work){await context.audioWorklet.addModule('/pcm.js');work=new AudioWorkletNode(context,'capture')}
  micStream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,channelCount:1}})
  micStream.getAudioTracks()[0].onended=stopMic
  context.createMediaStreamSource(micStream).connect(work);work.connect(context.destination)
  work.port.onmessage=e=>capture(e.data)
  $('mic').textContent='Stop microphone';$('mic').setAttribute('aria-pressed',true);connect()
 }catch(e){stopMic();report(e)}finally{$('mic').disabled=false}
}
document.querySelector('form').onsubmit=async e=>{
 e.preventDefault()
 if(pending)return statusLine('Wait for the current reply.')
 const text=$('prompt').value.trim()
 if(!text)return
 await unlock()
 if(full()){$('mode').value='turn_based';disconnect()}
 send(text);$('prompt').value=''
}
$('mode').onchange=$('voice').onchange=()=>{disconnect();slow=0;if(micStream)connect();else statusLine('Ready for input')}
$('reset').onclick=()=>{stopMic();cameraOff();shareOff();disconnect();$('log').replaceChildren();$('metrics').textContent='';statusLine('Session ended')}
async function monitor(){
 try{
  const s=await (await fetch('/stats')).json()
  $('stats').textContent=(s.engine?'Engine online':'Engine offline')+' · GPU '+s.gpu+' · RAM '+s.ram+'/'+s.total+' GiB'
 }catch{ $('stats').textContent='Monitor offline' }
 setTimeout(monitor,2500)
}
monitor()
// Report capture timing and dimensions only. Never persist microphone or frame data.
for(const id of ['display','cam']){
 const v=$(id)
 v.addEventListener('playing',()=>{
  const tr=v.srcObject?.getVideoTracks()[0]
  if(!tr)return
  const source=tr.getSettings().displaySurface||'camera'
  let count=0,start=performance.now()
  function sample(){
   if(v.srcObject?.getVideoTracks()[0]!==tr)return
   count++
   if(count===5){
    const details={source,width:v.videoWidth,height:v.videoHeight,elapsed:Math.round(performance.now()-start),frames:count}
    statusLine(source+' · '+details.width+' × '+details.height+' · live')
    fetch('/capture',{method:'POST',body:JSON.stringify(details)}).catch(report)
   }else v.requestVideoFrameCallback(sample)
  }
  v.requestVideoFrameCallback(sample)
 })
}
