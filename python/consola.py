# Baja y sube partidas de GTA VI entre la PS5 del usuario y este teléfono, a través de "PS5 Web File Manager"
# (https://github.com/owendswang/ps5-web-file-manager), que el usuario ya tiene corriendo en su consola.
# Parte de Taller de Partidas, versión modificada de Save Garage (no la oficial). GNU GPL v3, ver NOTICE.
#
# Lo que nunca hace: tocar otro archivo que no sea una partida de la historia, subir sin respaldo, ni reemplazar una
# partida que cambió en la consola desde que se bajó.
import hashlib
import http.client
import json
import os
import re
import threading
import time
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit

import laptop

PUERTO = 8888
MAXIMO = 64 * 1024 * 1024
RAIZ = '/user/home'
RUTA = re.compile(r'/user/home/[0-9A-Za-z]{1,16}/savedata_prospero/PPSA[0-9]{5}/sdimg_(SAVEDATASARC00(0[0-9]|1[0-4])|sce_sdmemory)')
ID = re.compile(r'[0-9]{8}-[0-9]{6}-[0-9a-f]{8}')
UNO = threading.Lock()          # una operación con la consola a la vez
app = None                      # el motor (engine/app.py), lo pone instalar()

MENSAJES = {
    'sin_conexion': 'La PS5 no respondió. Revisa la dirección, que el administrador de archivos esté abierto y que estén en la misma red.',
    'otro_programa': 'En ese puerto hay algo que no es PS5 Web File Manager.',
    'ocupada': 'El administrador de archivos está haciendo otra cosa. Espera a que termine e inténtalo otra vez.',
    'no_existe': 'Ese archivo ya no está en la consola.',
    'rechazado': 'El administrador de archivos no aceptó la operación.',
    'incompleto': 'La transferencia se cortó. No se cambió nada en la consola.',
    'ruta': 'Ese archivo no es una partida de la historia de GTA VI.',
    'sin_partidas': 'No encontré partidas de GTA VI en la consola.',
    'sin_origen': 'Esta partida no se bajó con esta pantalla, así que no sé dónde va. Ábrela desde la lista de tu PS5.',
    'sin_cifrar': 'Primero hay que cifrar los últimos cambios.',
    'cambio_en_consola': 'La partida cambió en la consola desde que la bajaste. No subí nada para no borrar tu avance. Ábrela de nuevo y repite los cambios.',
    'respaldo': 'No pude guardar el respaldo, así que no subí nada.',
    'no_coincide': 'Lo que quedó en la consola no es igual a lo que subí. No abras el juego: restaura el respaldo de abajo.',
    'sin_confirmar': 'La subida se cortó y no pude confirmar cómo quedó. No abras el juego: revisa la conexión y restaura el respaldo de abajo.',
    'sin_respaldo': 'Ese respaldo ya no está completo.',
    'practica': 'En el modo de práctica no se usa la consola.',
    'copia': 'No se pudo abrir esa copia. Tu partida no cambió.',
    'abierta': 'Hay otra partida abierta. Ciérrala primero.',
}


class Falla(Exception):
    def __init__(self, codigo, detalle=''):
        super().__init__(codigo)
        self.codigo, self.detalle = codigo, str(detalle)[:300]


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


class Administrador:
    """PS5 Web File Manager en la consola. Solo lista, baja y reemplaza partidas de la historia."""

    def __init__(self, host, puerto=PUERTO, espera=60):
        self.host, self.puerto, self.espera = host, puerto, espera

    def _pide(self, metodo, ruta, cuerpo=None, cabeceras=None, espera=None):
        c = http.client.HTTPConnection(self.host, self.puerto, timeout=espera or self.espera)
        try:
            c.request(metodo, ruta, body=cuerpo, headers=cabeceras or {})
            r = c.getresponse()
            datos = r.read(MAXIMO + 1)
            if len(datos) > MAXIMO:
                raise Falla('rechazado', 'respuesta demasiado grande')
            largo = r.getheader('Content-Length')
            if largo and largo.isdigit() and int(largo) != len(datos):
                raise Falla('incompleto', '%d de %s bytes' % (len(datos), largo))
            return r.status, datos
        except http.client.IncompleteRead as e:
            raise Falla('incompleto', e)
        except http.client.HTTPException as e:
            raise Falla('otro_programa', repr(e))
        except OSError as e:
            raise Falla('sin_conexion', e)
        finally:
            c.close()

    def _json(self, metodo, ruta, cuerpo=None, cabeceras=None, espera=None):
        estado, datos = self._pide(metodo, ruta, cuerpo, cabeceras, espera)
        try:
            j = json.loads(datos)
        except ValueError:
            j = None
        if not isinstance(j, dict) or 'ok' not in j:
            raise Falla('otro_programa', 'HTTP %d' % estado)
        if estado == 409 and 'another task' in str(j.get('error')):
            raise Falla('ocupada')
        if estado == 404:
            raise Falla('no_existe', j.get('error') or '')
        if estado >= 300 or not j['ok']:
            raise Falla('rechazado', '%s %s' % (estado, j.get('error') or j.get('error_code') or ''))
        return j

    def _forma(self, ruta, **valores):
        return self._json('POST', ruta, urlencode(valores).encode(), {'Content-Type': 'application/x-www-form-urlencoded'})

    def listar(self, carpeta, espera=None):
        j = self._json('POST', '/api/list?' + urlencode({'path': carpeta}), b'', espera=espera)
        if not isinstance(j.get('entries'), list):
            raise Falla('otro_programa')
        return [e for e in j['entries'] if isinstance(e, dict) and isinstance(e.get('name'), str)]

    def partidas(self, titulos):
        """Las partidas de la historia de todos los usuarios de la consola, la más reciente primero."""
        salida = []
        for u in self.listar(RAIZ):
            if u.get('type') != 'd':
                continue
            base = '%s/%s/savedata_prospero' % (RAIZ, u['name'])
            try:
                juegos = [j['name'] for j in self.listar(base) if j['name'] in titulos]
            except Falla as e:
                if e.codigo in ('no_existe', 'rechazado'):
                    continue            # un usuario sin partidas de PS5
                raise
            for t in juegos:
                for f in self.listar(base + '/' + t):
                    ruta = '%s/%s/%s' % (base, t, f['name'])
                    if f.get('type') == '-' and RUTA.fullmatch(ruta):
                        salida.append({'ruta': ruta, 'nombre': f['name'], 'usuario': u['name'], 'juego': t,
                                       'bytes': int(f.get('size') or 0), 'fecha': int(f.get('mtime') or 0)})
        return sorted(salida, key=lambda x: -x['fecha'])

    def bajar(self, ruta):
        if not RUTA.fullmatch(ruta):
            raise Falla('ruta')
        j = self._forma('/api/download/prepare', paths=ruta)
        estado, datos = self._pide('GET', '/api/download?id=%d' % int(j['task_id']))
        if estado != 200 or not datos:
            raise Falla('incompleto', 'HTTP %d' % estado)
        return datos

    def subir(self, ruta, datos):
        """Reemplaza una partida. El administrador escribe un archivo temporal y solo lo pone en su lugar al terminar."""
        if not RUTA.fullmatch(ruta):
            raise Falla('ruta')
        carpeta, nombre = ruta.rsplit('/', 1)
        t = self._forma('/api/upload/prepare', path=carpeta, src=nombre, total=len(datos), count=1, rels=nombre, sizes=len(datos))
        if not t.get('task_id'):
            raise Falla('rechazado', 'sin tarea')
        tarea = str(int(t['task_id']))
        try:
            self._json('POST', '/api/upload-file', datos, {
                'Content-Type': 'application/octet-stream', 'X-WFM-Task-ID': tarea, 'X-WFM-Index': '1',
                'X-WFM-Path': quote(carpeta, safe=''), 'X-WFM-Rel': quote(nombre, safe=''),
                'X-WFM-Size': str(len(datos)), 'X-WFM-Overwrite': '1'}, espera=180)
        except Falla:
            try:
                self._json('POST', '/api/upload/finish?' + urlencode({'task_id': tarea, 'interrupted': 1}), b'', espera=10)
            except Falla:
                pass
            raise
        self._json('POST', '/api/upload/finish?' + urlencode({'task_id': tarea}), b'')


# ---- lo que se recuerda en la carpeta de datos
def _lee(p, vacio):
    try:
        j = json.loads(Path(p).read_text('utf-8'))
        return j if isinstance(j, type(vacio)) else vacio
    except (OSError, ValueError):
        return vacio


def _guarda(p, datos):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = p.with_name(p.name + '.nuevo')
    n.write_text(json.dumps(datos), 'utf-8')
    os.replace(n, p)


def _ajustes():
    return app.DATA / 'taller-ps5.json'


def _origenes():
    return app.DATA / 'taller-origenes.json'


def _respaldos():
    return app.DATA / 'respaldos-ps5'


def administrador():
    a = _lee(_ajustes(), {})
    if not a.get('host'):
        raise Falla('sin_conexion', 'falta la dirección de la PS5')
    return Administrador(a['host'], int(a.get('puerto') or PUERTO))


def respaldar(ruta, datos):
    """Copia de lo que hay ahora en la consola, releída para confirmar que quedó bien. Devuelve su identificador."""
    h = huella(datos)
    ident = time.strftime('%Y%m%d-%H%M%S') + '-' + h[:8]
    d = _respaldos() / ident
    try:
        d.mkdir(parents=True, exist_ok=True)
        f = d / ruta.rsplit('/', 1)[1]
        with open(f, 'wb') as s:
            s.write(datos)
            s.flush()
            os.fsync(s.fileno())
        if huella(f.read_bytes()) != h:
            raise OSError('la copia no coincide')
        _guarda(d / 'info.json', {'ruta': ruta, 'sha256': h, 'bytes': len(datos), 'fecha': int(time.time())})
    except OSError as e:
        raise Falla('respaldo', e)
    laptop.encolar('consola', f.name, datos)
    return ident


def lista_respaldos():
    salida = []
    for d in _respaldos().glob('*'):
        i = _lee(d / 'info.json', {})
        if ID.fullmatch(d.name) and RUTA.fullmatch(str(i.get('ruta'))):
            salida.append({'id': d.name, 'nombre': i['ruta'].rsplit('/', 1)[1], 'usuario': i['ruta'].split('/')[3],
                           'bytes': i.get('bytes'), 'fecha': i.get('fecha')})
    return sorted(salida, key=lambda x: x['id'], reverse=True)


def reemplazar(adm, ruta, datos, esperada=None):
    """Respalda lo que hay, sube, y vuelve a bajar para confirmar. esperada: la huella que debe tener lo que hay."""
    actual = adm.bajar(ruta)
    if esperada is not None and huella(actual) != esperada:
        raise Falla('cambio_en_consola')
    ident = respaldar(ruta, actual)
    try:
        adm.subir(ruta, datos)
    except Falla as e:
        if e.codigo not in ('sin_conexion', 'incompleto', 'otro_programa'):
            raise                       # el administrador dijo que no: el original sigue en su lugar
        # se cortó: puede haber terminado o no; lo dice la consola
        try:
            quedo = huella(adm.bajar(ruta))
        except Falla:
            raise Falla('sin_confirmar', e.detalle)
        if quedo == huella(actual):
            raise Falla('incompleto', e.detalle)
        if quedo != huella(datos):
            raise Falla('no_coincide', e.detalle)
        return ident
    try:
        quedo = huella(adm.bajar(ruta))
    except Falla as e:
        raise Falla('sin_confirmar', e.detalle)
    if quedo != huella(datos):
        raise Falla('no_coincide')
    return ident


# ---- lo que pide la pantalla
def _abierta():
    """La partida cifrada abierta ahora: (carpeta de la sesión, info), o (None, None)."""
    with app.LOCK:
        if not app.STATE.get('localEdit') or not app.STATE.get('encrypted') or not app.STATE.get('session'):
            return None, None
        enc = Path(app.STATE['session']) / app.ENC_DIR
    return enc, app.enc_info(enc)


def _descifrada():
    """La partida abierta como quedó guardada en el teléfono: (nombre, contenido)."""
    with app.LOCK:
        s = app.STATE['slots'][0]
        return s.get('inner') or 'SARC0000', app.local_result(s).read_bytes()


def copia_abierta(_):
    """La pantalla avisa cuando terminó de descifrar una partida: su copia legible también va a la laptop."""
    if _abierta()[1] is not None:
        try:
            laptop.encolar('abierta', *_descifrada())
        except Exception:
            pass                            # es un extra: la partida ya está abierta
    return {'ok': True}


def estado(_=None):
    a = _lee(_ajustes(), {})
    enc, info = _abierta()
    with app.LOCK:
        interior = app.STATE['slots'][0].get('inner') if app.STATE.get('localEdit') and app.STATE.get('slots') else None
        sel, local, cifrada = app.STATE.get('selectionId'), bool(app.STATE.get('localEdit')), app.STATE.get('encrypted')
    own = app.own_state()
    o = _lee(_origenes(), {}).get(info['sha256']) if info else None
    return {'practica': PRACTICA, 'host': a.get('host') or own.get('host') or '', 'puerto': a.get('puerto') or PUERTO,
            'claves': app.xbox_keys() is not None, 'lista': bool(a.get('host')) and app.own_alone(),
            'hayAbierta': local, 'selectionId': sel, 'nombre': info['name'] if info else None, 'conOrigen': bool(o),
            'archivo': interior, 'guardadas': [{k: e[k] for k in ('id', 'name', 'modified', 'encrypted')}
                                               for e in app.local_edit_files() if e['platform'] in (None, 'ps5')][:20],
            'cifrada': bool(((cifrada or {}).get('export') or {}).get('upToDate')), 'respaldos': lista_respaldos()[:20],
            'laptop': laptop.estado(), 'copias': copias_para_practicar() if PRACTICA else []}


def preparar(b):
    """Revisa el administrador, el asistente de GarlicTransfer y las claves, y guarda lo que funcione."""
    host = b.get('host')
    f = app.worker_form({'host': host}, use=False)
    puerto = b.get('puerto', PUERTO)
    if isinstance(puerto, bool) or not isinstance(puerto, int) or not 1 <= puerto <= 65535:
        raise Falla('sin_conexion', 'puerto')
    r = {}
    try:
        Administrador(f['host'], puerto).listar(RAIZ, espera=8)
        r['archivos'] = {'ok': True}
        _guarda(_ajustes(), {'host': f['host'], 'puerto': puerto})
    except Falla as e:
        r['archivos'] = {'ok': False, 'mensaje': MENSAJES[e.codigo], 'detalle': e.detalle}
    if app.xbox_keys() is None:
        try:
            app.xbox_fetch_keys()
        except Exception as e:
            r['claves'] = {'ok': False, 'mensaje': 'No pude bajar el archivo de claves. Revisa que el teléfono tenga internet.',
                           'detalle': getattr(e, 'detail', '') or repr(e)[:200]}
    r.setdefault('claves', {'ok': True})
    t = app.worker_test({'host': f['host']})
    r['asistente'] = {'ok': bool(t['jobs'])}
    if t['jobs']:
        app.set_worker({'on': True, 'host': f['host'], 'use': 'first'})
    else:
        r['asistente']['mensaje'] = 'El asistente de GarlicTransfer no respondió. Vuelve a mandarlo a la PS5.'
    return dict(r, estado=estado())


def partidas(_):
    l = administrador().partidas(set(app.GTA_TITLES))
    if not l:
        raise Falla('sin_partidas')
    return {'partidas': l}


def abrir(b):
    ruta = b.get('ruta')
    if not isinstance(ruta, str) or not RUTA.fullmatch(ruta):
        raise Falla('ruta')
    with app.LOCK:
        if app.STATE.get('localEdit'):
            raise Falla('abierta')
    datos = administrador().bajar(ruta)
    respaldar(ruta, datos)              # el original, antes de cualquier cambio
    nombre, h = ruta.rsplit('/', 1)[1], huella(datos)
    subida = app.enc_store(nombre, datos)
    o = _lee(_origenes(), {})
    o[h] = {'ruta': ruta, 'ahora': h, 'fecha': int(time.time())}
    _guarda(_origenes(), dict(sorted(o.items(), key=lambda x: -x[1].get('fecha', 0))[:200]))
    return {'job': app.enc_open_start(subida['id'], nombre)}


def subir(b):
    enc, info = _abierta()
    if info is None or b.get('selectionId') != app.STATE.get('selectionId'):
        raise Falla('sin_cifrar')
    o = _lee(_origenes(), {})
    de = o.get(info['sha256'])
    if not de:
        raise Falla('sin_origen')
    with app.LOCK:
        al_dia = ((app.enc_public(app.STATE['session']) or {}).get('export') or {}).get('upToDate')
    if not al_dia:
        raise Falla('sin_cifrar')
    datos, nombre = app.enc_download(b['selectionId'])
    if nombre != de['ruta'].rsplit('/', 1)[1]:
        raise Falla('ruta')
    ident = reemplazar(administrador(), de['ruta'], datos, de['ahora'])
    de['ahora'] = huella(datos)
    _guarda(_origenes(), o)
    try:
        laptop.encolar('editada', *_descifrada())
    except Exception:
        pass                                # es un extra: la partida ya quedó en la consola
    laptop.encolar('subida', nombre, datos)
    return {'ok': True, 'respaldo': ident, 'nombre': nombre, 'estado': estado()}


def restaurar(b):
    ident = b.get('id')
    d = _respaldos() / str(ident)
    if not isinstance(ident, str) or not ID.fullmatch(ident):
        raise Falla('sin_respaldo')
    i = _lee(d / 'info.json', {})
    ruta = str(i.get('ruta'))
    try:
        datos = (d / ruta.rsplit('/', 1)[1]).read_bytes()
    except OSError:
        raise Falla('sin_respaldo')
    if not RUTA.fullmatch(ruta) or huella(datos) != i.get('sha256'):
        raise Falla('sin_respaldo')
    reemplazar(administrador(), ruta, datos)
    return {'ok': True, 'nombre': ruta.rsplit('/', 1)[1], 'estado': estado()}


def practicar(b):
    """En la práctica, después de cerrar: abre otra copia de una partida del modo normal, o la inventada si no hay ninguna."""
    import taller
    with app.LOCK:
        if app.STATE.get('localEdit'):
            raise Falla('abierta')
    propias = {taller.sesion_de(f).name: f for f in taller.partidas_propias(app.DATA)}
    if not propias and not b.get('id'):
        taller.abrir_inventada(app, MOTOR)
    elif b.get('id') in propias:
        try:
            taller.abrir_copia(app, propias[b['id']])
        except Exception as e:
            raise Falla('copia', type(e).__name__)
    else:
        raise Falla('copia')
    return {'ok': True}


def copias_para_practicar():
    import taller
    return [{'id': taller.sesion_de(f).name, 'nombre': f.name, 'fecha': int(f.stat().st_mtime)} for f in taller.partidas_propias(app.DATA)][:20]


PRACTICA, MOTOR = False, ''
ACCIONES = {'preparar': preparar, 'partidas': partidas, 'abrir': abrir, 'subir': subir, 'restaurar': restaurar, 'copia-abierta': copia_abierta,
            'laptop-conectar': laptop.conectar, 'laptop-enviar': laptop.enviar, 'laptop-olvidar': laptop.olvidar, 'notas': laptop.notas, 'notas-laptop': laptop.notas_laptop}


def instalar(motor, practica, raiz=''):
    """Agrega /api/taller/… al servidor del motor, con sus mismas reglas de quién puede pedir."""
    global app, PRACTICA, MOTOR
    app, PRACTICA, MOTOR = motor, practica, raiz
    laptop.DATOS = Path(motor.DATA)
    if not practica:
        laptop.iniciar(motor.DATA)
    get, post = motor.H._do_get, motor.H._do_post

    def atender(h, accion, metodo):
        if not h._local_only() or not motor.REQUEST.loopback:
            return h._send(403, {'error': 'forbidden'})
        try:
            if metodo == 'GET':
                return h._send(200, estado()) if accion == 'estado' else h._send(404, {'error': 'not_found'})
            fn = practicar if PRACTICA and accion == 'practicar' else ACCIONES.get(accion)
            n = int(h.headers.get('Content-Length') or 0)
            if fn is None or h.headers.get_content_type() != 'application/json':
                return h._send(404, {'error': 'not_found'})
            cuerpo = h._json_body(n)
            if PRACTICA and accion == 'practicar':
                return h._send(200, practicar(cuerpo))
            if PRACTICA:
                raise Falla('practica')
            if accion in ('notas', 'notas-laptop'):           # no espera ni hace esperar a las partidas
                return h._send(200, fn(cuerpo))
            if not UNO.acquire(blocking=False):
                raise Falla('ocupada')
            try:
                return h._send(200, fn(cuerpo))
            finally:
                UNO.release()
        except Falla as e:
            return h._send(409, {'error': e.codigo, 'mensaje': MENSAJES[e.codigo], 'detalle': e.detalle})
        except laptop.FallaLaptop as e:
            return h._send(409, {'error': e.codigo, 'mensaje': laptop.MENSAJES[e.codigo], 'detalle': e.detalle})
        except motor.Fail as e:
            texto = {'busy': 'Hay otro trabajo en curso. Espera a que termine.', 'worker_host': 'Escribe la dirección IP de tu PS5, por ejemplo 192.168.1.50.',
                     'not_signed_in': 'Falta preparar tu PS5: el asistente y el archivo de claves.'}.get(e.code, 'No se pudo completar.')
            return h._send(409, {'error': e.code, 'mensaje': texto, 'detalle': str(e.detail)[:300]})

    def con(original, metodo):
        def hacer(self):
            p = urlsplit(self.path).path
            return atender(self, p[len('/api/taller/'):], metodo) if p.startswith('/api/taller/') else original(self)
        return hacer

    motor.H._do_get, motor.H._do_post = con(get, 'GET'), con(post, 'POST')
