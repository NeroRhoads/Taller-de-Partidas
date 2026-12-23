"""Recibe en la computadora las copias de partidas que manda Taller de Partidas desde el teléfono. Solo usa Python.

    python recibir.py [--carpeta respaldos] [--puerto 8765]

Solo guarda: no borra, no reemplaza y no entrega ningún archivo. Solo acepta equipos de la red de casa que tengan el código.
Parte de Taller de Partidas (GNU GPL v3).
"""
import argparse
import hashlib
import hmac
import ipaddress
import os
import re
import secrets
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAXIMO = 64 * 1024 * 1024
NOMBRE = re.compile(r'SARC00[0-9]{2}|memory\.dat|sdimg_SAVEDATASARC00[0-9]{2}|sdimg_sce_sdmemory|notas\.txt')
FECHA = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}_[0-9]{2}-[0-9]{2}-[0-9]{2}')
MOMENTOS = {'consola': 'como estaba en la PS5 (cifrada)', 'abierta': 'recién abierta', 'editada': 'con tus cambios',
            'subida': 'lo que se subió a la PS5 (cifrada)', 'notas': 'tus comentarios'}
LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
TURNO = threading.Lock()


def limpia(codigo):
    return re.sub(r'[^A-Z0-9]', '', str(codigo).upper())


def firma(codigo, *partes):
    return hmac.new(limpia(codigo).encode(), '\n'.join(partes).encode(), hashlib.sha256).hexdigest()


def de_casa(ip):
    try:
        i = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return i.is_private or i.is_loopback or i.is_link_local


def guardar(raiz, fecha, momento, nombre, datos):
    """Deja la copia en su propia carpeta. Nunca pisa una que ya está; la misma copia dos veces cuenta como una."""
    for n in range(1, 100):
        d = Path(raiz) / (fecha + '_' + momento + ('' if n == 1 else '-%d' % n))
        f = d / nombre
        if f.exists():
            if f.read_bytes() == datos:
                return f, False
            continue
        d.mkdir(parents=True, exist_ok=True)
        t = d / (nombre + '.parte')
        with open(t, 'wb') as s:
            s.write(datos)
            s.flush()
            os.fsync(s.fileno())
        os.replace(t, f)
        return f, True
    raise OSError('demasiadas copias con la misma fecha')


def servidor(raiz, codigo, puerto=8765, donde='0.0.0.0', avisa=print):
    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        timeout = 60

        def log_message(self, *a):
            pass

        def di(self, estado, texto=''):
            b = texto.encode()
            self.send_response(estado)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(b)
            self.close_connection = True

        def do_GET(self):
            # el teléfono pregunta con un número al azar; contestar bien prueba que esta es su laptop, sin decir el código
            reto = self.headers.get('X-Taller-Reto', '')
            if not de_casa(self.client_address[0]) or self.path != '/hola' or not re.fullmatch('[0-9a-f]{32}', reto):
                return self.di(404)
            self.di(200, firma(codigo, 'hola', reto))

        def rechaza(self, e, largo):
            """Contesta y descarta lo que venía: si se corta con datos sin leer, Windows tira la conexión y el teléfono no ve la respuesta."""
            self.di(e); falta = int(largo)
            try:
                while falta > 0:
                    d = self.rfile.read(min(falta, 65536))
                    if not d: break
                    falta -= len(d)
            except OSError:
                pass

        def do_POST(self):
            c = self.headers
            fecha, momento, nombre, h = (c.get('X-Taller-' + k, '') for k in ('Fecha', 'Momento', 'Nombre', 'Huella'))
            largo = c.get('Content-Length', '')
            if not de_casa(self.client_address[0]) or self.path != '/copia' or not largo.isdigit() or not 0 < int(largo) <= MAXIMO:
                return self.di(400)
            if not hmac.compare_digest(firma(codigo, 'copia', fecha, momento, nombre, h, largo).encode(), c.get('X-Taller-Firma', '').encode('utf-8', 'replace')):
                avisa('Rechacé un envío con otro código, desde ' + self.client_address[0])
                return self.rechaza(403, largo)
            if not FECHA.fullmatch(fecha) or momento not in MOMENTOS or not NOMBRE.fullmatch(nombre):
                return self.rechaza(400, largo)
            datos = self.rfile.read(int(largo))
            if len(datos) != int(largo) or hashlib.sha256(datos).hexdigest() != h:
                return self.di(422)
            try:
                with TURNO:
                    f, nueva = guardar(raiz, fecha, momento, nombre, datos)
            except OSError as e:
                avisa('No pude guardar la copia: %s' % e)
                return self.di(507)
            if nueva:
                avisa('Recibida: %s, %s' % (f.relative_to(raiz), MOMENTOS[momento]))
            self.di(200, h)

    s = ThreadingHTTPServer((donde, puerto), H)
    s.daemon_threads = True
    return s


def codigo_de(raiz):
    """El código se crea una vez y se queda en la carpeta, para no volver a escribirlo en el teléfono."""
    p = Path(raiz) / 'codigo.txt'
    try:
        c = limpia(p.read_text('utf-8'))
        if len(c) == 12:
            return c
    except OSError:
        pass
    c = ''.join(secrets.choice(LETRAS) for _ in range(12))
    p.write_text(c, 'utf-8')
    return c


def direcciones():
    ips = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.168.255.255', 9))       # no manda nada: solo dice por qué red saldría
            ips.append(s.getsockname()[0])
    except OSError:
        pass
    try:
        ips += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    return [i for i in dict.fromkeys(ips) if de_casa(i) and not i.startswith('127.')]


def main():
    a = argparse.ArgumentParser(description='Recibe copias de partidas de Taller de Partidas')
    a.add_argument('--carpeta', default=str(Path(__file__).resolve().parent / 'respaldos'))
    a.add_argument('--puerto', type=int, default=8765)
    a.add_argument('--solo-aqui', action='store_true', help='solo este equipo, para pruebas')
    a = a.parse_args()
    raiz = Path(a.carpeta).resolve()
    raiz.mkdir(parents=True, exist_ok=True)
    c = codigo_de(raiz)
    try:
        s = servidor(raiz, c, a.puerto, '127.0.0.1' if a.solo_aqui else '0.0.0.0', lambda t: print(t, flush=True))
    except OSError as e:
        sys.exit('No pude abrir el puerto %d. ¿Ya hay otra ventana del receptor abierta? (%s)' % (a.puerto, e))
    print('Taller de Partidas: receptor de copias\n')
    print('  Dirección:  ' + ('   o   '.join(direcciones()) or 'no encontré la red; revisa el Wi-Fi'))
    print('  Código:     ' + '-'.join(c[i:i + 4] for i in (0, 4, 8)))
    print('  Carpeta:    ' + str(raiz))
    print('\nEscribe la dirección y el código en la app: Mi PS5 > Enviar copias a mi laptop.')
    print('Deja esta ventana abierta para recibir. Para terminar, ciérrala.\n', flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
