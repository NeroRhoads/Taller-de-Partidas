"""Adapta una copia de Save Garage para Taller de Partidas. Uso: python herramientas/adaptar.py <copia de Save Garage> <salida>

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
Cada cambio busca un texto exacto y se detiene si no lo encuentra, para no empaquetar algo a medias si Save Garage cambia.
"""
import json
import pathlib
import re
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
# el pelo: la respiración empieza apagada, porque mientras se mueve el visor nunca hace la pasada fina que suaviza los mechones
# (el botón sigue ahí para encenderla); más pasadas en el teléfono, y brillo también en el pelo negro, que se veía plano
cambia('ui/wardrobe/viewer.js', 'get on() { return this.pick ?? !view?.software; }', 'get on() { return this.pick ?? false; }')
cambia('ui/wardrobe/viewer.js', 'return phone() ? 12 :', 'return phone() ? 24 :')
cambia('ui/wardrobe/viewer-hair.js', 'vec3(0.022) * s1 + col * vec3(0.5, 0.4, 0.3) * s2', 'vec3(0.05) * s1 + (col * vec3(0.5, 0.4, 0.3) + vec3(0.012, 0.01, 0.009)) * s2')
# lo que esta versión no usa: Xbox, VODKA, GarlicSaves, vincular y la Transferencia de datos. Todas las secciones de edición siguen
# TallerBuscar (ui/por-confirmar.js) es temporal y solo sale sin partida abierta: aquí y en la ventana Mi PS5
cambia('ui/app.js', '  function viewConnect() {\n', '''  function viewConnect() {
    return `<section class="taller-inicio" data-no-i18n><h1>Abre una partida</h1>
        <p class="solo-normal">Baja una de tu PS5, sigue con una que ya tengas en el teléfono o abre un archivo.</p>
        <p class="solo-practica">Abre otra copia de tu partida, sigue una práctica que editaste o abre un archivo. Tu partida original no cambia.</p>
        <button type="button" class="mp-b mp-1" data-mp-abrir>Elegir partida</button>${window.TallerGuia?.boton() || ''}${window.TallerBuscar?.boton() || ''}</section>`;
''')
cambia('ui/app.js', '${xboxUI() ? window.SGXboxFlow.localPanel() : localPanel(s)}',
       '<section class="taller-inicio" data-no-i18n><h2 class="h3">Cuando termines</h2><p>Guarda tus cambios y luego súbela a tu PS5 o guarda una copia.</p><button type="button" class="mp-b mp-1" data-mp-abrir>Subir, guardar copia o cerrar</button></section>')
cambia('ui/app.js', 'const direct = !xboxUI() && st.localEdit && !st.encrypted', 'const direct = false && st.localEdit && !st.encrypted')
cambia('ui/app.js', "'Export the file, or prepare to send it to the PS5.'", "'Para subirla o guardar una copia, toca la barra de arriba.'")
cambia('ui/app.js', '${supportNudge()}<section class="hub"', '<section class="hub"')
cambia('ui/app.js', '  const stepGuide = topic => guideUrl(topic) ?', '  const stepGuide = topic => false && guideUrl(topic) ?')
cambia('ui/app.js', "{help: ['connect', 'not-listed']}]];", "{help: ['connect', 'not-listed']}]].filter(f => !f[2].view && !['send', 'connect'].includes(f[2].help?.[0]));")
cambia('ui/app.js', '    const list = FIND.map(([t, w, k, go]) => ({t, w, k, go}));',
       "    const list = FIND.filter(f => (f[3].tab && f[3].open !== 'platOut') || f[3].view === 'credits' || f[3].help?.[0] === 'edit').map(([t, w, k, go]) => ({t, w, k, go}));")
cambia('ui/app.js', '    for (const [g, name, , , answers] of HELP)\n', "    for (const [g, name, , , answers] of HELP.filter(x => x[0] === 'edit'))\n")
# el crédito que pide el NOTICE, también dentro de Créditos; sin la invitación al Discord de Save Garage, que no es de esta versión
cambia('ui/app.js', """<p class="note">Come say hello in the Save Garage community: <a href="${esc(dcInvite())}" data-sg-discord target="_blank" rel="noopener noreferrer">${esc('Join our Discord')}</a></p>""",
       """<p data-no-i18n>Taller de Partidas es una versión modificada, no la oficial. NotHGM no la hace, no la revisa ni le da soporte.<br><a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener noreferrer">Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)</a></p>""")
# looks listos (ui/looks-listos.js): atuendo, peinado y barba con un toque, por el mismo camino que el editor y la barbería
cambia('ui/app.js', '  function wdSubTabs(s, gunsHere, sub) {\n', """  window.TallerLooks?.conecta({
    archivo: () => slotOf(S.slot)?.file || '', borrador: f => draftOf(f),
    lee: async f => { await oeLoad(f); return OE.data[f] || {}; }, datos: f => OE.data[f],
    libre: (f, who, sl) => oeFree(f, who, oeChar(f, who), sl), pon: (f, who, slot, x) => oeSet(f, who, slot, x),
    pelo: (f, who, k, id) => bbSetPick(f, who, k, id), cuentaPelo: x => bbCount(x),
    dibuja: () => wdRender(true), abre: (f, who, slot) => oeOpen(f, who, slot),
    ve: who => { S.wd.who = who; }, avisa: (m, k) => toast(m, k)});
  function wdSubTabs(s, gunsHere, sub) {
""")
cambia('ui/app.js', '    return head + wdExpPanel() + `<h3 class="wd3-step-h wd3-what-h">', '    return head + (window.TallerLooks?.tarjetas(s.file) || \'\') + wdExpPanel() + `<h3 class="wd3-step-h wd3-what-h">')
# los nombres de las prendas en español también en la ventana Escribir
cambia('ui/wardrobe/index.js', "name: ctx.data?.item?.(id, who)?.name || ''}", "name: ctx.nombres?.[id] || ctx.data?.item?.(id, who)?.name || ''}")
cambia('ui/wardrobe/index.js', '    const d = ctx.builder.diff(who), check = me.ui.check[who]', '''    const d = ctx.builder.diff(who);
    try { ctx.nombres = await ctx.data.names([...d.added, ...d.removed, ...d.changed.map(c => c.id), ...o.pieces.map(p => p.id)], who); } catch { ctx.nombres = null; }
    if (!dlg.open || current !== me) return;
    const check = me.ui.check[who]''')
cambia('ui/index.html', '<title>Save Garage</title>', '<title>Taller de Partidas</title>')
cambia('ui/index.html', '<img src="art/wordmark.svg" alt="Save Garage" width="182" height="30">',
       '<img src="taller-logo.svg" alt="Taller de Partidas" width="214" height="30">')
cambia('ui/index.html', '  <script defer src="i18n.js"></script>',
       '  <link rel="stylesheet" href="taller.css">\n  <script defer src="i18n.js"></script>\n  <script defer src="taller.js"></script>\n  <script defer src="looks-listos.js"></script>\n  <script defer src="guia.js"></script>\n  <script defer src="por-confirmar.js"></script>\n  <script defer src="mi-ps5.js"></script>')
cambia('ui/index.html', '  <footer class="foot">\n', '''  <footer class="foot">
    <p class="credit" data-no-i18n><strong>Taller de Partidas es una versión modificada de Save Garage, no la oficial.</strong> NotHGM no la hace, no la revisa ni le da soporte.<br>
    <a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener">Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)</a></p>
''')
for f in ('taller.css', 'taller.js', 'mi-ps5.js', 'looks-listos.js', 'por-confirmar.js', 'taller-logo.svg'):
    shutil.copy2(AQUI / 'ui' / f, sal / 'ui' / f)
# la guía: la misma página de guia/index.html, sin nada de internet, metida en ui/guia.js
g = (AQUI / 'guia/index.html').read_text('utf-8')
estilo = re.search(r'<style>(.*?)</style>', g, re.S)[1].replace(':root{', ':host{').replace('body{', '.cuerpo{')
cuerpo, codigo = re.search(r'<body>(.*?)<script>(.*?)</script></body>', g, re.S).groups()
js = (AQUI / 'ui/guia.js').read_text('utf-8')
for a, b in (("/*GUIA_ESTILO*/''", json.dumps(estilo, ensure_ascii=False)), ("/*GUIA_CUERPO*/''", json.dumps(cuerpo, ensure_ascii=False)), ('/*GUIA_CODIGO*/', codigo)):
    assert js.count(a) == 1, a
    js = js.replace(a, b)
(sal / 'ui/guia.js').write_text(js, 'utf-8')
(sal / 'practica').mkdir()
shutil.copy2(AQUI / 'practica/SARC0001', sal / 'practica/SARC0001')
(sal / 'MODIFICADO.txt').write_text('''Taller de Partidas es una versión modificada de Save Garage, no la oficial.
Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
Cambios: herramientas/adaptar.py y python/taller.py, python/consola.py y ui/mi-ps5.js en https://github.com/NeroRhoads/Taller-de-Partidas
Apoya al autor original: https://savegarage.dev/support
''', 'utf-8')
print('listo:', sal)
