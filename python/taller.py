# Lanzador del motor de Save Garage dentro de la app Android (Chaquopy).
# Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
# Esta es una versión modificada, no la oficial.
import ipaddress
import json
import os
import socket
import sys
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

_iniciado = False
_error = None

# Android no deja que una app normal escuche en puertos menores a 1024, así que el motor usa estos
# y se anuncia a la PS5 en lugar de esperar su búsqueda en UDP 1006.
PUERTOS = {'SAVEGARAGE_DT_PORT': '41004', 'SAVEGARAGE_DT_DATA_PORT': '41005', 'SAVEGARAGE_DT_DISCOVERY_PORT': '41006'}
PUERTO_MODELOS = 8907
# Lo único de internet que se permite: el archivo público de claves, que el motor revisa con su huella.
PERMITIDOS = {'raw.githubusercontent.com'}
TIPOS = {'.glb': 'model/gltf-binary', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp'}


def es_local(host):
    """Si una dirección es de este teléfono o de la red de casa. Un nombre que no es una IP no cuenta."""
    try:
        ip = ipaddress.ip_address(str(host).split('%')[0])
    except ValueError:
        return host in ('', 'localhost', '<broadcast>')
    return ip.is_loopback or ip.is_private or ip.is_link_local or ip.is_multicast or ip.is_unspecified or str(ip) == '255.255.255.255'


def es_propio(host):
    try:
        ip = ipaddress.ip_address(str(host).split('%')[0])
    except ValueError:
        return host in ('', 'localhost')
    return ip.is_loopback or ip.is_unspecified


def cerrar_red(practica):
    """Deja al motor solo la red de casa (y el archivo de claves). En práctica, solo este teléfono."""
    resolver, conectar, conectar_ex, enviar = socket.getaddrinfo, socket.socket.connect, socket.socket.connect_ex, socket.socket.sendto
    publicas = set()
    pasa = es_propio if practica else es_local

    def permitido(host):
        return pasa(host) or (not practica and str(host) in publicas)

    def getaddrinfo(host, *a, **k):
        nombre = host.decode() if isinstance(host, bytes) else host
        if nombre is None or pasa(nombre):
            return resolver(host, *a, **k)
        if practica or nombre.lower().rstrip('.') not in PERMITIDOS:
            raise socket.gaierror(socket.EAI_NONAME, 'Taller de Partidas no se conecta a ' + nombre)
        r = resolver(host, *a, **k)
        publicas.update(x[4][0] for x in r)
        return r

    def revisa(s, destino):
        if s.family in (socket.AF_INET, socket.AF_INET6) and isinstance(destino, tuple) and not permitido(destino[0]):
            raise ConnectionRefusedError('Taller de Partidas no se conecta a %s' % (destino[0],))

    class Socket(socket.socket):
        def connect(self, destino):
            revisa(self, destino)
            return conectar(self, destino)

        def connect_ex(self, destino):
            try:
                revisa(self, destino)
            except OSError:
                return 111
            return conectar_ex(self, destino)

        def sendto(self, datos, *a):
            revisa(self, a[-1])
            return enviar(self, datos, *a)

    socket.getaddrinfo = getaddrinfo
    socket.socket = Socket


def servir_modelos(carpeta):
    """Los modelos 3D del usuario, solo para este teléfono, como los serviría una carpeta de Save Garage."""
    raiz = os.path.realpath(carpeta)

    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def do_GET(self):
            rel = unquote(urlsplit(self.path).path).lstrip('/')
            f = os.path.realpath(os.path.join(raiz, rel))
            tipo = TIPOS.get(os.path.splitext(f)[1].lower())
            datos = b''
            ok = tipo and f.startswith(raiz + os.sep) and os.path.isfile(f)
            if ok:
                with open(f, 'rb') as a:
                    datos = a.read()
            self.send_response(200 if ok else 404)
            self.send_header('Access-Control-Allow-Origin', '*')
            if ok:
                self.send_header('Content-Type', tipo)
                self.send_header('Cache-Control', 'no-cache' if tipo.endswith('json') else 'max-age=86400')
            self.send_header('Content-Length', str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)

    srv = ThreadingHTTPServer(('127.0.0.1', PUERTO_MODELOS), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, name='modelos', daemon=True).start()


def configurar(datos, hay_modelos):
    """Apunta el visor 3D a los modelos del teléfono, o lo apaga. Lo demás de config.json queda igual."""
    p = os.path.join(datos, 'config.json')
    try:
        with open(p, encoding='utf-8') as f:
            c = json.load(f)
    except (OSError, ValueError):
        c = {}
    c['models3d'] = {'assetsBase': 'http://127.0.0.1:%d/' % PUERTO_MODELOS if hay_modelos else ''}
    with open(p + '.nuevo', 'w', encoding='utf-8') as f:
        json.dump(c, f)
    os.replace(p + '.nuevo', p)


def start(raiz, datos, modelos='', practica=False):
    """Arranca el motor una sola vez por proceso. raiz: carpeta con engine/, vendor/ y ui/; datos: carpeta de datos
    (otra distinta en práctica); modelos: carpeta con manifest.json, o vacío; practica: partida inventada, sin red."""
    global _iniciado
    if _iniciado:
        return
    _iniciado = True
    os.makedirs(datos, exist_ok=True)
    os.environ.update({
        'HOME': datos,                       # Path.home() necesita HOME en Android
        'SAVEGARAGE_DATA': datos,
        'SAVEGARAGE_INPROC': '1',            # sin procesos: las herramientas de la PS5 corren como hilos
        'SAVEGARAGE_HTTP': 'python',         # sin curl: HTTPS desde Python con los certificados de Android
        'SAVEGARAGE_NETIFS': '1',            # sin psutil: IPs del teléfono con getifaddrs()
        'SAVEGARAGE_NO_BROWSER': '1',
    })
    os.environ.update(PUERTOS)
    for p in (os.path.join(raiz, 'vendor'), os.path.join(raiz, 'engine', 'workers'), os.path.join(raiz, 'engine')):
        if p not in sys.path:
            sys.path.insert(0, p)
    threading.Thread(target=_correr, args=(raiz, datos, modelos, bool(practica)), name='motor', daemon=True).start()


def _correr(raiz, datos, modelos, practica):
    global _error
    try:
        hay = bool(modelos) and os.path.isfile(os.path.join(modelos, 'manifest.json'))
        configurar(datos, hay)
        if hay:
            servir_modelos(modelos)
        with open(os.path.join(raiz, 'ui', 'taller-modo.json'), 'w', encoding='utf-8') as f:
            json.dump({'practica': practica, 'modelos': hay}, f)
        cerrar_red(practica)
        import app
        import consola
        consola.instalar(app, practica)
        if practica:
            with open(os.path.join(raiz, 'practica', 'SARC0001'), 'rb') as f:
                app.open_decrypted('SARC0001', f.read(), 'Partida de práctica')
        app.main()
    except BaseException:
        _error = traceback.format_exc()
        print(_error, flush=True)


def error():
    """El error con el que se detuvo el motor, o None si sigue bien."""
    return _error
