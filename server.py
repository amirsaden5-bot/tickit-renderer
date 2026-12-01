import os,hmac,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from render import render,SIZES
TOKEN=os.environ.get('TICKIT_RENDER_TOKEN','')
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!='/health':self.send_error(404);return
  b=json.dumps({'status':'ok','templates':list(SIZES),'version':'0.1'}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path!='/render':self.send_error(404);return
  if not TOKEN or not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+TOKEN):self.send_error(401);return
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=90_000_000:raise ValueError('Invalid body length')
   p=json.loads(self.rfile.read(n)); b=render(p['template'],p['fields']);self.send_response(200);self.send_header('Content-Type','image/jpeg');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
  except (ValueError,KeyError,TypeError,OSError) as e:
   b=json.dumps({'error':str(e)},ensure_ascii=False).encode();self.send_response(400);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
if __name__=='__main__':
 if not TOKEN:raise RuntimeError('Set TICKIT_RENDER_TOKEN before starting the service')
 ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler).serve_forever()
