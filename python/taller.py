# Lanzador del motor de Save Garage dentro de la app Android (Chaquopy).
# Basado en Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
# Esta es una versión modificada, no la oficial.
import os
import sys
import threading
import traceback

_iniciado = False
_error = None

# Android no deja que una app normal escuche en puertos menores a 1024, así que el motor usa estos
# y se anuncia a la PS5 en lugar de esperar su búsqueda en UDP 1006.
PUERTOS = {'SAVEGARAGE_DT_PORT': '41004', 'SAVEGARAGE_DT_DATA_PORT': '41005', 'SAVEGARAGE_DT_DISCOVERY_PORT': '41006'}


def start(raiz, datos):
    """Arranca el motor una sola vez por proceso. raiz: carpeta con engine/, vendor/ y ui/; datos: carpeta de datos."""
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
    threading.Thread(target=_correr, name='motor', daemon=True).start()


def _correr():
    global _error
    try:
        import app
        app.main()
    except BaseException:
        _error = traceback.format_exc()
        print(_error, flush=True)


def error():
    """El error con el que se detuvo el motor, o None si sigue bien."""
    return _error
