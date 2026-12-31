from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import os,subprocess,json,pathlib,socket
def stats():
    mem={k:int(v.split()[0]) for k,v in (line.split(':',1) for line in open('/proc/meminfo'))}
    total=mem['MemTotal']
    state=dict(ram=round((total-mem['MemAvailable'])/1048576,1),total=round(total/1048576,1),gpu='Unavailable',engine=False)
    try:
        with socket.create_connection(('127.0.0.1',19095),timeout=.4):state['engine']=True
    except OSError:pass
    try:
        util,used,cap=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],timeout=2,text=True).splitlines()[0].split(', ')
        state.update(gpu=f'{util}% · {used}/{cap} MiB',vram=int(used))
    except (OSError,subprocess.SubprocessError,ValueError):pass
    return state
class Page(BaseHTTPRequestHandler):
    def camera(self):
        if self.headers.get("Sec-Fetch-Site")!="same-origin" or self.headers.get("Sec-Fetch-Dest")!="image":
            return self.send_error(403)
        env=dict(os.environ,__EGL_VENDOR_LIBRARY_FILENAMES="/usr/share/glvnd/egl_vendor.d/50_mesa.json")
        pipeline="gst-launch-1.0 -q libcamerasrc ! video/x-raw,width=640,height=480 ! videoconvert ! videorate ! video/x-raw,framerate=10/1 ! jpegenc ! multipartmux boundary=cpmframe ! fdsink fd=1"
        proc=subprocess.Popen(pipeline.split(),stdout=subprocess.PIPE,env=env)
        try:
            self.send_response(200)
            self.send_header("Content-Type","multipart/x-mixed-replace; boundary=cpmframe")
            self.send_header("Cache-Control","no-store")
            self.send_header("Cross-Origin-Resource-Policy","same-origin")
            self.end_headers()
            self.connection.settimeout(3)
            while block:=proc.stdout.read1(65536):
                self.wfile.write(block)
        except OSError:pass
        finally:
            proc.terminate()
            try:proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    def do_POST(self):
        if self.path!='/capture' or self.headers.get('Origin') not in ('http://127.0.0.1:8765','http://localhost:8765'):
            return self.send_error(403)
        size=int(self.headers.get('Content-Length',0))
        if not 0<size<500:return self.send_error(400)
        info=json.loads(self.rfile.read(size))
        if info['source'] not in ('monitor','window','browser','camera'):return self.send_error(400)
        self.log_message("capture %s %dx%d %d frames in %d ms",info['source'],info['width'],info['height'],info['frames'],info['elapsed'])
        self.send_response(204)
        self.end_headers()
    def do_GET(self):
        if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765'):return self.send_error(403)
        if self.path=='/camera':return self.camera()
        if self.path=='/stats':body,mime=json.dumps(stats()).encode(),'application/json'
        elif self.path in ('/','/app.js','/pcm.js'):
            body=pathlib.Path(self.path[1:] or 'index.html').read_bytes()
            mime='text/html' if self.path=='/' else 'text/javascript'
        else:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' ws://127.0.0.1:19095; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',8765),Page).serve_forever()
