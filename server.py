"""MHT-CET practice server. Python 3.9+, no dependencies."""
import json, sqlite3, time, secrets, os, argparse, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
BASE=Path(__file__).resolve().parent
KEY=json.loads((BASE/'answer_key.json').read_text())
SUBJECTS=['physics','chemistry','mathematics']; DURATION=5400
DB=BASE/'attempts.sqlite3'; LOCK=threading.RLock()
def db():
 c=sqlite3.connect(DB);c.execute('CREATE TABLE IF NOT EXISTS attempts (id TEXT PRIMARY KEY, data TEXT NOT NULL)');return c
def save(a):
 with db() as c:c.execute('INSERT OR REPLACE INTO attempts VALUES (?,?)',(a['id'],json.dumps(a)))
def get(i):
 with db() as c:r=c.execute('SELECT data FROM attempts WHERE id=?',(i,)).fetchone()
 if not r:raise ValueError('Attempt not found. Start a new test.')
 return json.loads(r[0])
def phase(a,now=None):
 t=time.time() if now is None else now
 if a.get('submitted') or t>=a['start']+2*DURATION:return 3
 return 2 if t>=a['start']+DURATION else 1
def result(a):
 rows=[]; summary={}; score=0
 for s in SUBJECTS:
  marks=2 if s=='mathematics' else 1; sm=dict(score=0,max=50*marks,correct=0,wrong=0,unanswered=0,bonus=0,attempted=0)
  for n,k in enumerate(KEY['keys'][s],1):
   selected=a['answers'].get(f'{s}-{n}'); accepted=k if isinstance(k,list) else [k]; note=KEY['notes'].get(s,{}).get(str(n),'')
   if selected:sm['attempted']+=1
   if k is None:status='bonus'; earned=marks
   elif selected is None:status='unanswered';earned=0
   elif selected in accepted:status='correct';earned=marks
   else:status='wrong';earned=0
   sm[status]+=1;sm['score']+=earned;rows.append(dict(subject=s,n=n,selected=selected,correct=k,status=status,marks=earned,note=note))
  summary[s]=sm;score+=sm['score']
 return dict(score=score,max=200,subjects=summary,rows=rows)
def view(a):
 now=time.time();p=phase(a,now)
 if p==3 and not a.get('submitted'):a['submitted']=a['start']+2*DURATION;save(a)
 return dict(id=a['id'],name=a['name'],phase=p,remaining=max(0,(a['start']+DURATION*p-now)) if p<3 else 0,totalRemaining=max(0,a['start']+2*DURATION-now) if p<3 else 0,answers=a['answers'],visited=a['visited'],review=a['review'],result=result(a) if p==3 else None)
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(BASE/'public'),**kw)
 def do_GET(self):
  path=urlparse(self.path).path
  if path.startswith('/api/'):self.api('GET');return
  super().do_GET()
 def do_POST(self):self.api('POST')
 def send_json(self,v,status=200):
  b=json.dumps(v,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def api(self,method):
  try:
   path=urlparse(self.path).path
   body={}
   if method=='POST':
    length=int(self.headers.get('Content-Length','0'))
    if length>20000:raise ValueError('Request too large')
    body=json.loads(self.rfile.read(length) or b'{}')
   with LOCK:
    if path=='/api/start' and method=='POST':
     a=dict(id=secrets.token_urlsafe(24),name=str(body.get('name','Candidate')).strip()[:80] or 'Candidate',start=time.time(),answers={},visited=[],review=[],submitted=None);save(a)
    elif path.startswith('/api/attempt/'):
     bits=path.strip('/').split('/');a=get(bits[2]); action=bits[3] if len(bits)>3 else '';p=phase(a)
     if method=='POST' and action=='update':
      s=body.get('subject');n=body.get('n');op=body.get('op');v=body.get('value')
      if not (s in SUBJECTS and type(n)==int and 1<=n<=50):raise ValueError('Invalid question')
      if p==3 or (s=='mathematics')!=(p==2):raise ValueError('This section is locked.')
      k=f'{s}-{n}'
      if k not in a['visited']:a['visited'].append(k)
      if op in ('save','review','clear'):
       if v not in (None,'A','B','C','D'):raise ValueError('Invalid option')
       if op=='clear' or v is None:a['answers'].pop(k,None)
       else:a['answers'][k]=v
       if op=='review':
        if k not in a['review']:a['review'].append(k)
       elif k in a['review']:a['review'].remove(k)
      elif op!='visit':raise ValueError('Invalid action')
      save(a)
     elif method=='POST' and action=='submit':
      if p==1:raise ValueError('Final submission is enabled in Mathematics only.')
      if p==2:a['submitted']=time.time();save(a)
     elif method!='GET' or action:raise ValueError('Unknown action')
    else:raise ValueError('Unknown API endpoint')
    self.send_json(view(a))
  except (ValueError,IndexError,TypeError,KeyError) as e:self.send_json({'error':str(e)},400)
  except Exception as e:print(e);self.send_json({'error':'Server error. Try again.'},500)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=int(os.environ.get('PORT','8000')));parser.add_argument('--host',default='127.0.0.1');args=parser.parse_args();server=ThreadingHTTPServer((args.host,args.port),Handler);print(f'MHT-CET practice: http://{args.host}:{args.port}',flush=True);server.serve_forever()
