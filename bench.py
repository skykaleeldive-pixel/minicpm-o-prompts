"""Local functional probes. No recordings or images are saved."""
import base64,ctypes as c,io,json,os,subprocess,time,wave,sys,threading
import numpy as np
from PIL import Image
from websockets.sync.client import connect
from server import stats

def fixture(visual=False):
    # Deterministic test utterance only. Assistant output always comes from MiniCPM.
    lib=c.CDLL("libespeak-ng.so.1")
    rate=lib.espeak_Initialize(2,0,None,0)
    data=[]
    @c.CFUNCTYPE(c.c_int,c.POINTER(c.c_short),c.c_int,c.c_void_p)
    def callback(ptr,n,_):
        if n:data.append(c.string_at(ptr,n*2))
        return 0
    lib.espeak_SetSynthCallback(callback)
    lib.espeak_SetVoiceByName(b'en-us')
    text=b'What color is the large rectangle in the center? Answer with one word.' if visual else b'What is seven plus eight? Say only the answer.'
    assert lib.espeak_Synth(text,len(text)+1,0,1,0,0,None,None)==0
    x=np.frombuffer(b''.join(data),dtype='<i2')
    return np.interp(np.arange(0,len(x),rate/16000),np.arange(len(x)),x).astype('<i2').tobytes()
def float_pcm(x):
    return (np.frombuffer(x,dtype='<i2').astype('<f4')/32768).tobytes()
def play(x,rate):
    subprocess.run(['pw-play','--raw','--rate',str(rate),'--channels','1','--format','s16','-'],input=x,check=True)
def microphone(visual=False):
    p=subprocess.Popen(['pw-record','--raw','--rate','16000','--channels','1','--format','s16','-'],stdout=subprocess.PIPE)
    x=fixture(visual)
    def emit():
        time.sleep(.6)
        play(x,16000)
    worker=threading.Thread(target=emit)
    worker.start()
    try:return p.stdout.read(len(x)+48000)
    finally:
        p.terminate();p.wait();worker.join()
def camera():
    command='gst-launch-1.0 -q libcamerasrc ! video/x-raw,width=640,height=480 ! videoconvert ! jpegenc ! identity eos-after=32 ! fdsink fd=1'
    start=time.monotonic()
    frames=subprocess.check_output(command.split(),env=dict(os.environ,__EGL_VENDOR_LIBRARY_FILENAMES='/usr/share/glvnd/egl_vendor.d/50_mesa.json'),stderr=subprocess.DEVNULL,timeout=12).split(b'\xff\xd9')[:-1]
    print('camera fps including startup',len(frames)/(time.monotonic()-start))
    frame=frames[-1]+b'\xff\xd9'
    assert np.asarray(Image.open(io.BytesIO(frame))).std()>3
    return frame
def b64(x):return base64.b64encode(x).decode()
def run(case):
    duplex=case=='duplex'
    voice=case in ('speech','combined','duplex')
    before=time.monotonic()
    with connect('ws://127.0.0.1:19095/backend',proxy=None,max_size=32<<20,ping_interval=None,close_timeout=3) as ws:
        def send(t,**kw):ws.send(json.dumps(dict(type=t,**kw)))
        send('session.init',payload=dict(system_prompt='Streaming Speech Conversation. Listen carefully and answer the spoken question in English.' if duplex else '',mode='full_duplex' if duplex else 'turn_based',use_tts=voice))
        init=json.loads(ws.recv(timeout=300))
        if init['type']!='session.created':raise RuntimeError(init)
        print(case,'session seconds',round(time.monotonic()-before,2),stats(),flush=True)
        parts=[]
        if case in ('camera','combined','video','marker'):
            raw=camera()
            if case in ('marker','combined'):
                from PIL import ImageDraw
                image=Image.open(io.BytesIO(raw))
                ImageDraw.Draw(image).rectangle((80,60,560,420),fill='red')
                out=io.BytesIO()
                image.save(out,format='JPEG')
                raw=out.getvalue()
                if case=='marker':parts.append(dict(type='text',text='What color is the large rectangle in the center? Reply with one English word.'))
            img=b64(raw)
            parts.append(dict(type='image',data=img))
        if case in ('mic','audio','combined'):
            parts.append(dict(type='audio',data=b64(float_pcm(microphone(case=='combined') if case!='audio' else fixture()))))
        if case in ('mic','combined'):
            parts.append(dict(type='text',text='Answer the spoken question in the same language as the speaker. Use English if uncertain.'))
        if case in ('camera','video'):parts.append(dict(type='text',text='In ten words describe the scene.'))
        if case in ('speech','text'):parts.append(dict(type='text',text='Say exactly: Hello, the local speaker test is working.'))
        if duplex:x=bytes(64000)+fixture()+bytes(32000*7)
        for i in range(len(x)//32000 if duplex else 3 if case=='video' else 1):
            req=dict(input_id=str(i),max_slice_nums=1)
            if duplex:req['force_listen']=i<2;req['audio']=dict(source='base64',format='pcm_f32le',data=b64(float_pcm(x[i*32000:(i+1)*32000])))
            else:req.update(streaming=True,messages=[dict(role='user',content=parts)],tts=dict(enabled=voice),generation=dict(max_new_tokens=48))
            start=time.monotonic()
            send('input.append',input=req)
            first={};audio=[];text=''
            while True:
                e=json.loads(ws.recv(timeout=180))
                if e['type']=='response.done' or (duplex and e.get('kind')=='listen'):break
                if e['type'] in ('session.closed','error'):raise RuntimeError(e)
                kind=e.get('kind')
                first.setdefault(kind,round(time.monotonic()-start,3))
                if kind=='audio':audio.append(base64.b64decode(e['audio']))
                if kind=='text':text+=e['text']
            result=dict(case=case,elapsed=round(time.monotonic()-start,3),first=first,metrics=e.get('metrics'),memory=stats(),reply=e.get('text') or text)
            if audio:
                samples=np.frombuffer(b''.join(audio),'<f4')
                result.update(seconds=len(samples)/24000,rms_dbfs=float(20*np.log10(np.sqrt(np.mean(samples**2))+1e-12)),clip_fraction=float(np.mean(abs(samples)>=1)))
                if not duplex:play((np.clip(samples,-1,1)*26000).astype('<i2').tobytes(),24000)
            print(json.dumps(result),flush=True)
        send('session.close')
if __name__=='__main__':run(sys.argv[1])
