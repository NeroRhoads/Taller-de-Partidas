# Manda copias de las partidas a la laptop del usuario, por la red de casa (laptop/recibir.py es quien las recibe).
# Parte de Taller de Partidas, versión modificada de Save Garage (no la oficial). GNU GPL v3, ver NOTICE.
#
# Es un extra: nada de aquí detiene ni hace fallar abrir, editar o subir. Lo que no se pudo mandar espera en una cola.
import hashlib
import hmac
import http.client
import ipaddress
import json
import os
import re
import secrets
import threading
import time
from pathlib import Path

PUERTO = 8765
COLA = 200                      # copias en espera como máximo; al pasar, se quita la más vieja (solo la copia de envío)
CADA = 60                       # segundos entre intentos si hay algo esperando
ARCHIVO = re.compile(r'[0-9]{4}(-[0-9]{2}){2}_[0-9]{2}(-[0-9]{2}){2}~[0-9]{6}~(consola|abierta|editada|subida)~[A-Za-z0-9_.]{8,30}')
DATOS = None                    # carpeta de datos, la pone iniciar()
AVISO, CANDADO, ENVIO = threading.Event(), threading.RLock(), threading.Lock()
ultimo = {'ok': None, 'cuando': None, 'error': None}
MENSAJES = {
    'laptop_datos': 'Escribe la dirección y el código de 12 letras y números que muestra la ventana del receptor en tu laptop.',
    'laptop_sin_conexion': 'La laptop no respondió. Revisa que el receptor esté abierto, que estén en el mismo Wi-Fi y que el Firewall de Windows lo permita.',
    'laptop_codigo': 'Contestó, pero el código no coincide. Escríbelo otra vez como aparece en la laptop.',
    'notas_datos': 'No hay comentarios que mandar, o son demasiado largos.',
    'notas_sin_laptop': 'Tus comentarios están guardados en el teléfono. Para mandarlos, conecta antes tu laptop en Mi PS5, Enviar copias a mi laptop.',
    'laptop_guardar': 'La laptop recibió la copia, pero no pudo guardarla. Revisa el espacio en disco.',
}


class FallaLaptop(Exception):
    def __init__(self, codigo, detalle=''):
        super().__init__(codigo)
        self.codigo, self.detalle = codigo, str(detalle)[:200]


def limpia(codigo):
    return re.sub(r'[^A-Z0-9]', '', str(codigo or '').upper())


def firma(codigo, *partes):
    return hmac.new(limpia(codigo).encode(), '\n'.join(partes).encode(), hashlib.sha256).hexdigest()


def _ajustes():
    try:
        j = json.loads((DATOS / 'taller-laptop.json').read_text('utf-8'))
        return j if isinstance(j, dict) and j.get('host') and j.get('codigo') else None
    except (OSError, ValueError, TypeError):
        return None


def _cola():
    try:
        return sorted(p for p in (DATOS / 'envios-laptop').iterdir() if ARCHIVO.fullmatch(p.name))
    except (OSError, TypeError):
        return []


def estado():
    a = _ajustes()
    return {'activa': bool(a), 'host': a['host'] if a else '', 'pendientes': len(_cola()), **ultimo}


def _pide(a, metodo, ruta, cuerpo, cabeceras, espera):
    c = http.client.HTTPConnection(a['host'], int(a.get('puerto') or PUERTO), timeout=espera)
    try:
        c.request(metodo, ruta, body=cuerpo, headers=cabeceras)
        r = c.getresponse()
        return r.status, r.read(200).decode('utf-8', 'replace')
    except (OSError, http.client.HTTPException) as e:
        raise FallaLaptop('laptop_sin_conexion', repr(e))
    finally:
        c.close()


def saludar(a):
    """Confirma que ahí está la laptop del usuario antes de mandarle nada."""
    reto = secrets.token_hex(16)
    e, t = _pide(a, 'GET', '/hola', None, {'X-Taller-Reto': reto}, 6)
    if e != 200 or not hmac.compare_digest(t.encode(), firma(a['codigo'], 'hola', reto).encode()):
        raise FallaLaptop('laptop_codigo', 'HTTP %d' % e)


def conectar(b):
    host, _, puerto = str(b.get('host') or '').strip().partition(':')
    codigo = limpia(b.get('codigo'))
    try:
        ip = ipaddress.ip_address(host)
        puerto = int(puerto or PUERTO)
    except ValueError:
        raise FallaLaptop('laptop_datos')
    if ip.version != 4 or not (ip.is_private or ip.is_loopback) or not 1 <= puerto <= 65535 or len(codigo) != 12:
        raise FallaLaptop('laptop_datos')
    a = {'host': str(ip), 'puerto': puerto, 'codigo': codigo}
    saludar(a)
    with CANDADO:
        n = DATOS / 'taller-laptop.json.nuevo'
        n.write_text(json.dumps(a), 'utf-8')
        os.replace(n, DATOS / 'taller-laptop.json')
    ultimo.update(ok=True, cuando=int(time.time()), error=None)
    AVISO.set()
    return estado()


def olvidar(_=None):
    """Deja de enviar y borra la cola. Los respaldos del teléfono y lo que ya está en la laptop no se tocan."""
    with CANDADO:
        (DATOS / 'taller-laptop.json').unlink(missing_ok=True)
        for p in _cola():
            p.unlink(missing_ok=True)
        _nota().unlink(missing_ok=True)
    ultimo.update(ok=None, cuando=None, error=None)
    return estado()


_n = 0


def encolar(momento, nombre, datos):
    """Deja una copia lista para mandar. Nunca falla hacia afuera: si no se puede, solo no hay copia en la laptop."""
    global _n
    try:
        with CANDADO:
            if not _ajustes():
                return
            _n = (_n + 1) % 1000000
            d = DATOS / 'envios-laptop'
            d.mkdir(parents=True, exist_ok=True)
            f = d / ('%s~%06d~%s~%s' % (time.strftime('%Y-%m-%d_%H-%M-%S'), _n, momento, nombre))
            t = d / ('parte-%d' % _n)
            t.write_bytes(datos)
            os.replace(t, f)
            for p in _cola()[:-COLA]:
                p.unlink(missing_ok=True)
        AVISO.set()
    except Exception as e:
        ultimo.update(ok=False, error=repr(e)[:200])


# ---- comentarios del usuario (ui/por-confirmar.js, temporal). Aparte de las copias: su propio archivo, su propio candado y sin
# tocar 'ultimo' ni la cola, para que nada de aquí detenga ni retrase las partidas
NOTA = threading.Lock()


def _nota():
    return DATOS / 'notas-laptop.txt'


def notas(b):
    t = b.get('texto')
    if not isinstance(t, str) or not t.strip() or len(t) > 40000:
        raise FallaLaptop('notas_datos')
    if not _ajustes():
        raise FallaLaptop('notas_sin_laptop')
    try:
        with NOTA:
            n = DATOS / 'notas-laptop.nuevo'
            n.write_bytes(t.encode('utf-8', 'replace'))
            os.replace(n, _nota())          # la última ya trae todo: reemplaza a la que estuviera esperando
    except OSError as e:
        raise FallaLaptop('notas_datos', repr(e))
    return {'pendientes': 0 if enviar_notas() else 1}


def enviar_notas():
    """True si ya no queda ninguna por mandar."""
    with NOTA:
        a = _ajustes()
        try:
            datos = _nota().read_bytes()
        except OSError:
            return True
        if not a:
            return False
        try:
            saludar(a)
            fecha, h, largo = time.strftime('%Y-%m-%d_%H-%M-%S'), hashlib.sha256(datos).hexdigest(), str(len(datos))
            e, t = _pide(a, 'POST', '/copia', datos, {
                'Content-Type': 'application/octet-stream', 'X-Taller-Fecha': fecha, 'X-Taller-Momento': 'notas', 'X-Taller-Nombre': 'notas.txt',
                'X-Taller-Huella': h, 'X-Taller-Firma': firma(a['codigo'], 'copia', fecha, 'notas', 'notas.txt', h, largo)}, 6)
            if e != 200 or t != h:
                return False
            _nota().unlink(missing_ok=True)
            return True
        except (FallaLaptop, OSError):
            return False


def enviar(_=None):
    """Manda lo que espera, en orden. Cada copia sale de la cola solo cuando la laptop confirma que la guardó."""
    with ENVIO:
        a = _ajustes()
        if not a or not _cola():
            return estado()
        try:
            saludar(a)
            for p in _cola():
                fecha, _x, momento, nombre = p.name.split('~')
                try:
                    datos = p.read_bytes()
                except FileNotFoundError:
                    continue                # se quitó mientras tanto
                h, largo = hashlib.sha256(datos).hexdigest(), str(len(datos))
                e, t = _pide(a, 'POST', '/copia', datos, {
                    'Content-Type': 'application/octet-stream', 'X-Taller-Fecha': fecha, 'X-Taller-Momento': momento,
                    'X-Taller-Nombre': nombre, 'X-Taller-Huella': h, 'X-Taller-Firma': firma(a['codigo'], 'copia', fecha, momento, nombre, h, largo)}, 60)
                if e != 200 or t != h:
                    raise FallaLaptop('laptop_codigo' if e == 403 else 'laptop_guardar', 'HTTP %d' % e)
                p.unlink(missing_ok=True)
            ultimo.update(ok=True, cuando=int(time.time()), error=None)
        except FallaLaptop as e:
            ultimo.update(ok=False, error=MENSAJES[e.codigo])
        except OSError as e:
            ultimo.update(ok=False, error=repr(e)[:200])
        return estado()


def _vigila():
    while True:
        AVISO.wait(CADA if _ajustes() and (_cola() or _nota().exists()) else None)
        AVISO.clear()
        try:
            enviar()
        except Exception as e:
            ultimo.update(ok=False, error=repr(e)[:200])
        try:
            enviar_notas()                  # siempre después de las copias
        except Exception:
            pass


def iniciar(datos):
    global DATOS
    DATOS = Path(datos)
    AVISO.set()                             # lo que quedó esperando de la vez pasada
    threading.Thread(target=_vigila, name='laptop', daemon=True).start()
