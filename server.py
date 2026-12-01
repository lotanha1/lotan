from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json, random, threading
from engine import generate, analyze, build_network
ROOT = Path(__file__).parent
lock = threading.Lock()
rng = random.Random(42)
step = 0
graph = build_network()
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global step
        path = urlparse(self.path).path
        if path == '/api/sample':
            with lock:
                step += 1
                row = generate(rng, step)
                status, residual, advice = analyze(row)
                graph.nodes['Junction']['status'] = status
                row.update(status=status, residual=residual, recommendation=advice)
            body = json.dumps(row).encode(); kind='application/json'
        elif path == '/api/network':
            body=json.dumps({'nodes':list(graph.nodes), 'edges':list(graph.edges)}).encode(); kind='application/json'
        elif path == '/':
            body=(ROOT/'index.html').read_bytes(); kind='text/html; charset=utf-8'
        else:
            self.send_error(404); return
        self.send_response(200); self.send_header('Content-Type',kind); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
if __name__ == '__main__':
    print('AquaShield: http://127.0.0.1:8000',flush=True)
      ThreadingHTTPServer(('0.0.0.0', int(__import__('os').environ.get('PORT', 8000))), Handler).serve_forever()
