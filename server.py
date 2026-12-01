from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json, random, threading, os
from engine import generate, analyze, build_network
from engineering import benchmark, physical_lab, classroom_whatif, resilience_lab
from intelligence import assessment, comparison
from final_demo import audit, explain
from scenario import simulate
ROOT=Path(__file__).resolve().parent
lock=threading.Lock(); rng=random.Random(42); step=0; graph=build_network()
class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.respond(False)
    def do_GET(self): self.respond(True)
    def respond(self, send_body):
        global step
        u=urlparse(self.path); path=u.path; kind='application/json'
        if path=='/api/sample':
            with lock:
                if send_body: step+=1
                row=generate(rng if send_body else random.Random(42),step)
                status,residual,advice=analyze(row)
                row.update(status=status,residual=residual,recommendation=advice)
            body=json.dumps(row).encode()
        elif path=='/api/network':
            body=json.dumps({'nodes':list(graph.nodes),'edges':list(graph.edges)}).encode()
        elif path=='/api/lab':
            mode=parse_qs(u.query).get('mode',['normal'])[0]
            try: body=json.dumps(benchmark(mode)).encode()
            except ValueError: self.send_error(400); return
        elif path in ('/api/physics','/api/whatif'):
            mode=parse_qs(u.query).get('mode',['normal' if path=='/api/physics' else 'standard'])[0]
            try: body=json.dumps(physical_lab(mode) if path=='/api/physics' else classroom_whatif(mode)).encode()
            except ValueError: self.send_error(400); return
        elif path=='/api/resilience':
            mode=parse_qs(u.query).get('mode',['normal'])[0]
            try: body=json.dumps(resilience_lab(mode)).encode()
            except ValueError: self.send_error(400); return
        elif path=='/api/assessment':
            try: body=json.dumps(assessment(parse_qs(u.query).get('mode',['normal'])[0])).encode()
            except ValueError: self.send_error(400); return
        elif path=='/api/comparison': body=json.dumps(comparison()).encode()
        elif path in ('/api/audit','/api/explain'):
            q=parse_qs(u.query); mode=q.get('mode',['normal'])[0]
            try: body=json.dumps(audit(mode) if path=='/api/audit' else explain(mode,q.get('topic',['summary'])[0])).encode()
            except ValueError: self.send_error(400); return
        elif path=='/api/duplicates':
            mode=parse_qs(u.query).get('mode',['normal'])[0]
            if mode not in ('normal','duplicate'): self.send_error(400); return
            records=list(range(12)) + ([3,4,5] if mode=='duplicate' else [])
            count=len(records)-len(set(records))
            body=json.dumps({'total':len(records),'duplicates':count,'explanation':'נדרש אימות מקור הרשומות.' if count else 'לא נמצאו מזהים כפולים.'}).encode()
        elif path=='/api/scenario':
            try: body=json.dumps(simulate(parse_qs(u.query).get('mode',['availability'])[0])).encode()
            except ValueError: self.send_error(400); return
        elif path=='/api/version': body=b'{"version":"1.6"}' 
        elif path=='/health': body=b'OK'; kind='text/plain'
        elif path in ('/','/index.html'): body=(ROOT/'index.html').read_bytes(); kind='text/html; charset=utf-8'
        else: self.send_error(404); return
        self.send_response(200); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers()
        if send_body: self.wfile.write(body)
if __name__=='__main__':
    port=int(os.environ.get('PORT',8000)); print(f'AquaShield running on port {port}',flush=True)
    ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
