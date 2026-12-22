"""Adapta una copia de Save Garage para Taller de Partidas. Uso: python herramientas/adaptar.py <copia de Save Garage> <salida>

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
Cada cambio busca un texto exacto y se detiene si no lo encuentra, para no empaquetar algo a medias si Save Garage cambia.
"""
import pathlib
import shutil
import sys

AQUI = pathlib.Path(__file__).resolve().parent.parent
sg, sal = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
if sal.exists():
    shutil.rmtree(sal)
sal.mkdir(parents=True)
for d in ('engine', 'vendor', 'ui'):
    shutil.copytree(sg / d, sal / d, ignore=shutil.ignore_patterns('__pycache__'))
for f in ('NOTICE', 'LICENSE', 'CREDITS.md'):
    shutil.copy2(sg / f, sal / f)


def cambia(archivo, viejo, nuevo):
    p = sal / archivo
    t = p.read_bytes().decode('utf-8').replace('\r\n', '\n')
    if t.count(viejo) != 1:
        sys.exit(f'::error::{archivo}: esperaba una vez y encontré {t.count(viejo)}: {viejo[:80]}')
    p.write_bytes(t.replace(viejo, nuevo).encode('utf-8'))


# ---- motor
cambia('engine/app.py', 'keys = _codec_keys() if relayworker.load_token() else None', 'keys = _codec_keys()')   # el cifrado con tu propia PS5
cambia('engine/app.py', '\n    UPDATER.start()\n', '\n')                       # sin avisos de versiones de Save Garage
# ---- interfaz
cambia('ui/i18n.js', "localStorage.getItem(KEY) || 'en'", "localStorage.getItem(KEY) || 'es'")          # en español de inicio
cambia('ui/app.js', "NW3.on = localStorage.getItem(NW3_KEY) === '1'", "NW3.on = localStorage.getItem(NW3_KEY) !== '0'")   # el guardarropa 3D, activo
# en Android la página se ensancha un momento al abrir el editor 3D y este se quedaba con el diseño de tableta
cambia('ui/index.html', 'content="width=device-width, initial-scale=1"', 'content="width=device-width, initial-scale=1, minimum-scale=1"')
cambia('ui/wardrobe/index.js', 'layoutFor(window.innerWidth || 1280)', 'layoutFor(document.documentElement.clientWidth || window.innerWidth || 1280)')
cambia('ui/wardrobe/index.js', 'setLayout(ctx, window.innerWidth);', 'setLayout(ctx, document.documentElement.clientWidth || window.innerWidth);')
# calidad 3D Normal de inicio también en teléfonos (con 4 GB o menos, o si la vista se cae, sigue bajando sola a Simple)
cambia('ui/quality3d.js', "return typeof e.matchMedia === 'function' && e.matchMedia('(max-width: 720px), (pointer: coarse)').matches;", 'return false;')
cambia('ui/index.html', '<title>Save Garage</title>', '<title>Taller de Partidas</title>')
cambia('ui/index.html', '<img src="art/wordmark.svg" alt="Save Garage" width="182" height="30">',
       '<img src="taller-logo.svg" alt="Taller de Partidas" width="214" height="30">')
cambia('ui/index.html', '  <script defer src="i18n.js"></script>',
       '  <link rel="stylesheet" href="taller.css">\n  <script defer src="i18n.js"></script>\n  <script defer src="taller.js"></script>\n  <script defer src="mi-ps5.js"></script>')
cambia('ui/index.html', '  <footer class="foot">\n', '''  <footer class="foot">
    <p class="credit" data-no-i18n><strong>Taller de Partidas es una versión modificada de Save Garage, no la oficial.</strong> NotHGM no la hace, no la revisa ni le da soporte.<br>
    <a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener">Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)</a></p>
''')
for f in ('taller.css', 'taller.js', 'mi-ps5.js', 'taller-logo.svg'):
    shutil.copy2(AQUI / 'ui' / f, sal / 'ui' / f)
(sal / 'practica').mkdir()
shutil.copy2(AQUI / 'practica/SARC0001', sal / 'practica/SARC0001')
(sal / 'MODIFICADO.txt').write_text('''Taller de Partidas es una versión modificada de Save Garage, no la oficial.
Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
Cambios: herramientas/adaptar.py y python/taller.py, python/consola.py y ui/mi-ps5.js en https://github.com/NeroRhoads/Taller-de-Partidas
Apoya al autor original: https://savegarage.dev/support
''', 'utf-8')
print('listo:', sal)
