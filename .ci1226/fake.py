import http.server, json, os, ssl, sys
from urllib.parse import urlparse, parse_qs
FAIL = os.path.exists('/tmp/fail')
INV = {'in_long': 25, 'in_short': 2}
def lines(i, start, limit):
    n = INV[i]; end = min(start + limit, n)
    return {'object': 'list', 'has_more': end < n, 'total_count': n, 'url': f'/v1/invoices/{i}/lines',
            'data': [{'id': f'il_{i}_{k}', 'object': 'line_item', 'amount': 4000, 'currency': 'usd'} for k in range(start + 1, end + 1)]}
def inv(i):
    return {'id': i, 'object': 'invoice', 'created': 1766000000, 'currency': 'usd', 'total': 4000 * INV[i], 'lines': lines(i, 0, 10)}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); p = u.path.split('/')[2:]; st = 200
        if p == ['events']: b = {'object': 'list', 'has_more': False, 'data': [{'id': 'evt_' + i, 'object': 'event', 'data': {'object': {'id': i, 'object': 'invoice'}}} for i in INV]}
        elif p == ['invoices']: b = {'object': 'list', 'has_more': False, 'data': [inv(i) for i in INV]}
        elif p[0] == 'invoices' and len(p) == 2: b = inv(p[1])
        elif p[0] == 'invoices' and p[2] == 'lines':
            if os.path.exists('/tmp/fail'): st, b = 500, {'error': {'type': 'api_error', 'message': 'down'}}
            else:
                a = q.get('starting_after', [None])[0]
                b = lines(p[1], int(a.split('_')[-1]) if a else 0, int(q.get('limit', ['10'])[0]))
        else: st, b = 404, {'error': {'type': 'invalid_request_error', 'message': 'no route ' + self.path}}
        d = json.dumps(b).encode(); self.send_response(st); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self, f, *a): open('/tmp/req.log', 'a').write(self.path + '\n')
s = http.server.ThreadingHTTPServer(('127.0.0.1', 443), H)
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain('/tmp/crt.pem', '/tmp/key.pem')
s.socket = c.wrap_socket(s.socket, server_side=True); s.serve_forever()
