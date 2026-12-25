"""Local single-user UI. Start with python poc/demo.py."""
from http.server import HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from nerdawy import setup,answer
import json,subprocess,sys
db=setup()
class Handler(BaseHTTPRequestHandler):
    def send(self,b,t):
        self.send_response(200)
        self.send_header('Content-Type',t+'; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path!='/':return self.send_error(404)
        self.send(Path(__file__).with_name('demo.html').read_bytes(),'text/html')
    def do_POST(self):
        if self.path!='/ask' or self.headers.get('Content-Type')!='application/json':return self.send_error(400)
        try:
            q=json.loads(self.rfile.read(min(3000,int(self.headers['Content-Length']))))
            if not isinstance(q,str):raise ValueError
        except Exception:return self.send_error(400)
        if q=='/tests':
            run=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','.'],cwd=Path(__file__).resolve().parent,capture_output=True,text=True)
            result=('TESTS',run.stderr)
        else: result=answer(db,q)
        self.send(json.dumps(result).encode(),'application/json')
if __name__=='__main__':
    print('Open http://127.0.0.1:8765')
    HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
