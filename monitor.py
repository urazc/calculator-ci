import argparse
import json
import html
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from app_logger import LOG


def read_events():
    events = []
    if LOG.exists():
        with LOG.open(encoding='utf-8') as f:
            for line in f:
                try:
                    event = json.loads(line)
                    if isinstance(event, dict):
                        events.append(event)
                except ValueError:
                    continue
    return events


def dashboard():
    events = read_events()
    counts = Counter(e.get('level') for e in events)
    total = sum(counts[k] for k in ('INFO', 'WARNING', 'ERROR'))
    rate = 100 * counts['ERROR'] / total if total else 0
    latest = events[-1] if events else {}
    esc = lambda value: html.escape(str(value if value is not None else '—'))
    rows = ''.join('<tr>' + ''.join('<td>' + esc(e.get(k)) + '</td>' for k in ('timestamp','level','operation','error_type','duration_ms','version','os')) + '</tr>' for e in reversed(events[-50:]))
    cards = [('Recorded operations', total), ('Successful', counts['INFO']), ('Warnings', counts['WARNING']), ('Errors', counts['ERROR']), ('Error rate', f'{rate:.1f}%'), ('Last reported version', latest.get('version','No events'))]
    tiles = ''.join(f'<section><small>{esc(k)}</small><strong>{esc(v)}</strong></section>' for k,v in cards)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="3"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Calculator Monitor</title><style>
    body{{font:16px system-ui;background:#f1f5f9;color:#172033;margin:0;padding:32px}}main{{max-width:1200px;margin:auto}}h1{{margin-bottom:4px}}.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:24px 0}}section{{background:white;border:1px solid #dbe3ed;border-radius:12px;padding:20px}}strong{{display:block;font-size:28px;margin-top:10px}}table{{border-collapse:collapse;width:100%;background:white}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #dbe3ed}}th{{background:#e2e8f0}}.scroll{{overflow:auto}}p,small{{color:#475569}}</style></head><body><main><h1>Calculator Monitor</h1><p>Local application monitoring · Refreshes every 3 seconds</p><div class="tiles">{tiles}</div><h2>Recent events</h2><div class="scroll"><table><thead><tr><th>UTC time</th><th>Level</th><th>Operation</th><th>Error type</th><th>Duration (ms)</th><th>Version</th><th>OS</th></tr></thead><tbody>{rows}</tbody></table></div><p>{'Waiting for application events.' if not events else 'Showing up to 50 recent events.'} No events does not prove that the application is healthy.</p><p>Log: {esc(LOG)}</p></main></body></html>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/':
            self.send_error(404)
            return
        try:
            body = dashboard().encode('utf-8')
        except OSError:
            self.send_error(500, 'Unable to read application log')
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8080)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        print(f'Open http://127.0.0.1:{args.port} (Ctrl+C to stop)')
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
