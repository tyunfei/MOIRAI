"""Regression test: GET query strings must not break static dashboard routes."""
import http.client, sys, threading, unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import serve

class RouteTests(unittest.TestCase):
    def test_dashboard_routes(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), serve.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for path, expected in [('/',200),('/?utm_source=chatgpt.com',200),('/index.html',200),('/app.js?v=2',200),('/style.css?v=2',200),('/unknown?x=1',404)]:
                with self.subTest(path=path):
                    conn = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                    try:
                        conn.request('GET', path)
                        response = conn.getresponse()
                        self.assertEqual(response.status, expected)
                        response.read()
                    finally:
                        conn.close()
        finally:
            server.shutdown(); server.server_close(); thread.join()
