"""Una PS5 de mentira para las pruebas: contesta como PS5 Web File Manager (upload.c, download.c y list.c), en memoria."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit


class Consola:
    def __init__(self, archivos, puerto=0):
        self.archivos, self.tareas, self.sig, self.falla, self.subidas = dict(archivos), {}, 1, None, 0
        yo = self

        class H(BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *a):
                pass

            def j(self, codigo, **k):
                b = json.dumps(dict({'ok': codigo < 300}, **k)).encode()
                self.send_response(codigo)
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                t = yo.tareas.pop(int(parse_qs(urlsplit(self.path).query)['id'][0]), None)
                if t is None or t[0] != 'baja':
                    return self.j(404, error='active task not found')
                b = yo.archivos[t[1]]
                self.send_response(200)
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                if yo.falla == 'corta_bajada':
                    self.wfile.write(b[:len(b) // 2])
                    self.close_connection = True
                    return
                self.wfile.write(b)

            def do_POST(self):
                u = urlsplit(self.path)
                n = int(self.headers.get('Content-Length') or 0)
                cuerpo = self.rfile.read(n)
                q = {k: v[0] for k, v in parse_qs(u.query).items()}
                f = {k: v[0] for k, v in parse_qs(cuerpo.decode()).items()} if 'form' in (self.headers.get('Content-Type') or '') else {}
                if u.path == '/api/list':
                    if yo.falla == 'ocupada':
                        return self.j(409, error='another task is running')
                    base, e = q['path'].rstrip('/') + '/', {}
                    for p, b in yo.archivos.items():
                        if p.startswith(base):
                            nombre, _, resto = p[len(base):].partition('/')
                            e[nombre] = {'name': nombre, 'path': base + nombre, 'type': 'd' if resto else '-', 'mode': 511,
                                         'size': 0 if resto else len(b), 'mtime': 1797000000 + len(e)}
                    return self.j(200, path=base, entries=list(e.values())) if e else self.j(404, error='No such file')
                if u.path == '/api/download/prepare':
                    if f['paths'] not in yo.archivos:
                        return self.j(404, error='file not found')
                    yo.sig += 1
                    yo.tareas[yo.sig] = ('baja', f['paths'])
                    return self.j(200, task_id=yo.sig, version='1')
                if u.path == '/api/upload/prepare':
                    yo.sig += 1
                    yo.tareas[yo.sig] = ('sube', f['path'] + '/' + f['rels'])
                    return self.j(200, task_id=yo.sig, offsets={})
                if u.path == '/api/upload-file':
                    h = self.headers
                    p = unquote(h['X-WFM-Path']) + '/' + unquote(h['X-WFM-Rel'])
                    assert yo.tareas[int(h['X-WFM-Task-ID'])] == ('sube', p) and h['X-WFM-Overwrite'] == '1' and int(h['X-WFM-Size']) == n
                    if yo.falla == 'rechaza':
                        return self.j(500, error='not writable', error_code='upload_failed')
                    if yo.falla != 'corta_antes':
                        yo.archivos[p] = cuerpo if yo.falla != 'corrompe' else cuerpo[:-1] + b'?'
                        yo.subidas += 1
                    if yo.falla in ('corta_antes', 'corta_despues'):
                        yo.falla = None
                        self.close_connection = True
                        return self.connection.close()
                    return self.j(200)
                if u.path == '/api/upload/finish':
                    return self.j(200)
                return self.j(404, error='not found')

        self.srv = ThreadingHTTPServer(('127.0.0.1', puerto), H)
        self.srv.daemon_threads = True
        self.puerto = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()
