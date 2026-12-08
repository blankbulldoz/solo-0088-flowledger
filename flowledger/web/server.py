from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sqlite3
from ..custody.catalog import Missing
from ..wire.errors import Invalid
from . import routes
from .html import h, page


MAX_BODY = 4 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(10)
        super().setup()

    def do_GET(self):
        self.handle_request(routes.get)

    def do_POST(self):
        self.handle_request(routes.post)

    def handle_request(self, operation):
        try:
            operation(self, self.server.workbench)
        except Missing as exc:
            self.problem(404, str(exc))
        except Invalid as exc:
            self.problem(400, str(exc))
        except (ValueError, UnicodeError, RecursionError):
            self.problem(400, '请求编码、JSON 格式或数字无效')
        except sqlite3.OperationalError:
            self.problem(503, '本地证据库暂不可用')
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            return

    def body(self):
        raw = self.headers.get('Content-Length', '')
        if not raw.isascii() or not raw.isdecimal() or len(raw) > 8:
            raise Invalid('需要有效的请求长度')
        size = int(raw)
        if not 0 < size <= MAX_BODY:
            raise Invalid('请求长度超出限制')
        data = self.rfile.read(size)
        if len(data) != size:
            raise Invalid('请求未接收完整')
        return data.decode('utf-8')

    def send(self, status, content_type, raw, filename=None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; form-action 'self'; frame-ancestors 'none'")
        if filename:
            self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(raw)

    def html(self, content, status=200):
        self.send(status, 'text/html; charset=utf-8', content.encode('utf-8'))

    def json(self, content, status=200, filename=None):
        raw = json.dumps(content, ensure_ascii=True, separators=(',', ':')).encode()
        self.send(status, 'application/json; charset=utf-8', raw, filename)

    def redirect(self, location):
        self.send_response(303)
        self.send_header('Location', location)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def problem(self, status, why):
        if self.path.startswith('/api/'):
            self.json({'error': why}, status)
        else:
            self.html(page('无法打开', '请求反馈', f'<section class="panel"><h1>{h(why)}</h1>'
                           '<p><a href="/">返回采集入口</a></p></section>'), status)


def open_server(port, workbench):
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.workbench = workbench
    return server
