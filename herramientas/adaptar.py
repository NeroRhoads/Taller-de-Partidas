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
# Watch It hace comprar uno de los conjuntos de Nola: mientras no se termine, los botones que añaden todo dejan fuera las 72 prendas
# de Lucia que vende esa tienda (inventario del juego 1.0.2.1). No se ofrecen para quitar: pueden ser compradas.
NOLA = (
    '02dad88b 0db1f724 1016725b 12218da4 169288e9 1ddbb195 1e886604 240fdc5a 283dec85 2a8310c1 2b393269 2beab321 '
    '2beeb3a1 2e253f6e 306788ad 356dd6ec 36f36229 3ec38d8f 4526856c 4949086f 49737a3b 4a682c73 4ddb4aae 52763997 '
    '536c21f7 53ad3617 56cecf54 5a6acbe2 5a98b754 6cac4f35 6d3b06ac 6ffaf0ae 7a6deab8 7ba5a300 7e11cc52 801094c7 '
    '86afec11 8b373824 8e90803f 8fc8b43f 95b4268a 9d8ddcd1 ab8e0c0d ad480381 b0e82355 b9d0a892 c3377285 c3c3af5b '
    'c7c4eb4b ca1e3d2d ca9c200b ce4f518f d0c60d9e d17e4eb4 d23fb8bb d4abd12b d7099130 d7e4213a d8e3dab8 daaa1caa '
    'dc56d04a df709aa2 e4ff3154 e54f9bec e7694a4a e832a1b2 ecac0e87 edbb4cec f3d6736b f41cffd6 fa77580b fdce7ad1 ').split()
# Afternoon Delight manda a Bargain World (el punto de su guion cae en esa tienda): lo mismo con las prendas de los dos inventarios.
BARGAIN_L = (
    '011d5983 0300020b 037c9843 0595ad5a 05aaf38d 0609c70b 068c4c99 07393e68 080c7449 08d808c1 0913b88f 0b59a7fd '
    '0e328364 146da4e6 14b2719f 16a82461 16d36fa0 17f05d18 1826846d 1e35c368 1e8b042d 2662c789 2716b38d 27723dcb '
    '27a1912c 2cb6e427 3245ed89 345a5fc5 3554ac92 366752bc 37d61c5a 38a78861 3acc2404 3bfc95ae 3d974526 3df62253 '
    '41c88ac5 429c2ead 44584a99 453a0c46 45b8d964 49e1b68a 4bf1e1db 501a5369 5146030e 52166615 53aac432 54db90a5 '
    '57bf7fa6 5a5f98f2 5f83656d 5fad1b6c 5ff8b2d8 633c252a 641eb8fb 65783ce6 6728353e 69bb712b 6aac16f5 6e374980 '
    '7157c161 72314c98 75c48204 771890c7 779c9088 7b4b6daa 7dc4b661 7e861573 8018ed43 835e0c5e 84007036 84593146 '
    '85271ebb 855230c4 88488729 8b3649f4 8d0c7b36 8d5b76c8 916e7de6 92e3ba34 93753f51 94bc036d 97919758 99aad10d '
    '9a1f432c 9c36858f 9f4b1fb3 a19e6c8c a3ea7cab a8b2d707 ac4ae783 ad0814b3 af02f583 b04c2d10 b274ea8b bb637e12 '
    'bc6f388f bd3cb9a0 bee5f599 c07ce3d8 c0def5cb c30fdf1b c87c3a47 c87f9baa ca1fc812 cddfc841 cec146d1 cedf9884 '
    'd00e5af3 d2240e19 d8d0ab2a d940a341 d95e4621 dad619dd dd11a726 df4c7173 dfbba273 dfc6b69f e0a53c0f e0e0ab92 '
    'e6ac4964 e7eb5b5c eb02335a ebbac146 ecab9b51 ecac6fce ed6b51e8 f1402ef3 f5b2fcb4 f800af82 f971b4dd faeb0090 '
    'fd042ce6 fd25f510 ').split()
BARGAIN_J = (
    '020ebcbf 0211d64c 02b7f402 043f3284 0803acae 09f7a3cf 0e0d0449 0ed51219 0f0d6b03 1027b2ae 106c6539 1834442a '
    '183ffc97 1ab4520f 1bbd475a 1e27f91d 229c39a7 252e869b 2daac14c 2dcac8a0 304a5503 316fdd79 3409baa0 37bb6f32 '
    '386cad17 38b3064e 390039d4 41e3d654 476da3c3 488790c6 4a4c9454 4aaf4872 4b29df27 4f99069e 51a775db 56a86d2b '
    '5724e6ea 5842303f 594d7b7a 5a5d67ce 5af1f65f 5dded85f 5df434aa 606e6e37 64c75659 665284bd 6684af71 684cddeb '
    '69a0931f 69b9934d 6adcbad2 7137b2cf 723ff14a 7291d2f9 732894d3 74e7d780 76017954 761e546a 778d2732 7a77c77b '
    '7ac80209 7ba8dfee 7c0437e2 7cb72c81 7d148782 7d8410e0 83a994a4 854a5ac4 8ae42321 8b4e776f 8eab7a22 8ecbb36f '
    '8fc0ec78 9177303f 93ed5ec6 95b520e0 99170d20 99874f5f 9e508cf3 a2b0b315 a2e792b9 a413af92 a4e1df9b a7a8387d '
    'a9eecb28 aa78e9e0 ac5855f5 ac9d3dc1 ace9ce5d adadd0d1 ae86c478 af376e4c b054f163 b190300a b2135678 b2d0382b '
    'b4c876e1 bc71ad83 c04b24aa c1b815f1 c2587b78 c2c0155d c2e3561c c332a2bd c4e3a6c8 c9bf0b89 cfc2d5d6 d12f9c6c '
    'd180f357 d43f4b5a d47238c1 d69960b0 d8dd95a6 da2b891c dae62ed7 db1930cd dd0039b9 e0abae69 e0b83b9a e202d665 '
    'e2d6e4b6 e2e45b33 e3625100 e3f8c1fe e6187f46 e634dc46 e64eef79 e9fbd290 eb51a0a5 ed42ccd2 ef62cc78 f0301902 '
    'f61308cd f64f7c7b f9f575bd ff5e50aa ').split()
cambia('engine/storyblock.py', "    {'id': 'afternoondelight', 'title': 'Afternoon Delight', 'chapter': 2, 'done': (0xf7fabd00,)},   # mtl_cont\n",
       f"    {{'id': 'afternoondelight', 'title': 'Afternoon Delight', 'chapter': 2, 'done': (0xf7fabd00,), 'items': {{'lucia': {BARGAIN_L!r}, 'jason': {BARGAIN_J!r}}}}},\n")
cambia('engine/storyblock.py', "    {'id': 'watchit', 'title': 'Watch It', 'chapter': 4, 'done': (0xd39f75a7,)},                    # clb_promo, Nola\n",
       f"    {{'id': 'watchit', 'title': 'Watch It', 'chapter': 4, 'done': (0xd39f75a7,), 'items': {{'lucia': {NOLA!r}, 'jason': []}}}},\n")
cambia('engine/storyblock.py', "'done': any(r in done for r in m['done'])}\n                        for m in SHOP_STEPS]", "'done': any(r in done for r in m['done']), 'items': m.get('items')}\n                        for m in SHOP_STEPS]")
cambia('engine/storyblock.py', "    pend = {w: set() for w in CHARACTERS}\n    for m in MISSIONS:\n",
       "    pend = {w: set() for w in CHARACTERS}\n    for m in out['shopSteps']:\n        for w in CHARACTERS if m['items'] and not m['done'] else ():\n            pend[w].update(int(h, 16) for h in m['items'][w])\n    for m in MISSIONS:\n")
cambia('ui/app.js', "sbOf(file).shopSteps || [] : []).filter(m => !m.done);", "sbOf(file).shopSteps || [] : []).filter(m => !m.done && !m.items);")
cambia('ui/app.js', "    return sbLeft(file, who).filter(m => (m.items", "    return [...sbLeft(file, who), ...(sbOf(file)?.shopSteps || []).filter(m => !m.done && m.items)].filter(m => (m.items")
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
cambia('ui/app.js', '${supportNudge()}${vipNudge()}<section class="hub"', '<section class="hub"')
cambia('ui/app.js', '  const stepGuide = topic => guideUrl(topic) ?', '  const stepGuide = topic => false && guideUrl(topic) ?')
cambia('ui/app.js', "{help: ['connect', 'not-listed']}]];", "{help: ['connect', 'not-listed']}]].filter(f => !f[2].view && !['send', 'connect'].includes(f[2].help?.[0]));")
cambia('ui/app.js', '    const list = FIND.map(([t, w, k, go]) => ({t, w, k, go}));',
       "    const list = FIND.filter(f => (f[3].tab && f[3].open !== 'platOut') || f[3].view === 'credits' || f[3].help?.[0] === 'edit').map(([t, w, k, go]) => ({t, w, k, go}));")
cambia('ui/app.js', '    for (const [g, name, , , answers] of HELP)\n', "    for (const [g, name, , , answers] of HELP.filter(x => x[0] === 'edit'))\n")
# el crédito que pide el NOTICE, también dentro de Créditos; sin la invitación al Discord de Save Garage, que no es de esta versión
cambia('ui/app.js', """<p class="note">Come say hello in the Save Garage community: <a href="${esc(dcInvite())}" data-sg-discord target="_blank" rel="noopener noreferrer">${esc('Join our Discord')}</a></p>""",
       """<p data-no-i18n>Taller de Partidas es una versión modificada, no la oficial. NotHGM no la hace, no la revisa ni le da soporte.<br><a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener noreferrer">Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)</a></p>""")
# formas de llevar prendas que el juego mismo escribió en la partida del usuario (PS5, 26/12/2026). La blusa blanca f92f9309 es la
# negra 249d1f28 en otro color: mismo modelo, misma forma
cambia('engine/outfiteditor.py', "(0xbe0ca13f, 0x44e21c90)}, 'lucia': set()}",
       "(0xbe0ca13f, 0x44e21c90),\n                      (0x46cefaec, 0x1e2f0834), (0x7d927213, 0x44e21c90), (0x34cc5ba9, 0xcb0c56d7)},\n"
       "            'lucia': {(0x249d1f28, 0x05c36e72), (0xf92f9309, 0x05c36e72), (0xa86884d4, 0x0ca9532a)}}")
# looks listos (ui/looks-listos.js): atuendo, peinado y barba con un toque, por el mismo camino que el editor y la barbería
cambia('ui/app.js', '  function wdSubTabs(s, gunsHere, sub) {\n', """  window.TallerLooks?.conecta({
    archivo: () => slotOf(S.slot)?.file || '', borrador: f => draftOf(f),
    lee: async f => { await oeLoad(f); return OE.data[f] || {}; }, datos: f => OE.data[f],
    libre: (f, who, sl) => oeFree(f, who, oeChar(f, who), sl), pon: (f, who, slot, x) => oeSet(f, who, slot, x),
    pelo: (f, who, k, id) => bbSetPick(f, who, k, id), cuentaPelo: x => bbCount(x),
    dibuja: () => wdRender(true), abre: (f, who, slot) => oeOpen(f, who, slot),
    ver: async (f, who, slot, l, label) => { nw3Set(true); NW3.look = {file: f, who, slot, label, kits: l.prendas, pelo: l.pelo}; await oeOpen(f, who, slot); },
    guardado: () => { const s = slotOf(S.slot); return !!s && !dirty(s); },
    ve: who => { S.wd.who = who; }, avisa: (m, k) => toast(m, k)});
  function wdSubTabs(s, gunsHere, sub) {
""")
cambia('ui/app.js', '    return head + wdExpPanel() + `<h3 class="wd3-step-h wd3-what-h">', '    return head + (window.TallerLooks?.tarjetas(s.file) || \'\') + wdExpPanel() + `<h3 class="wd3-step-h wd3-what-h">')
# el pelo del editor 3D (ui/pelo-barberia.js): se ve como una prenda más, pero se guarda por Barbería, que es donde el juego lo tiene
B = 'ui/wardrobe/builder.js'
cambia(B, "  const part = (id, w) => item(id, w)?.part || m3d(id, w)?.slot || '';", """  const part = (id, w) => item(id, w)?.part || m3d(id, w)?.slot || '';
  const esPelo = (id, w) => { try { return !!host.pelo?.(w, id); } catch { return false; } };
  const cabello = who => { const w = who_(who), p = now(w).pieces, ids = p.map(x => x.id).filter(id => esPelo(id, w)); return {ids, solo: !!ids.length && ids.length === p.length}; };""")
cambia(B, "    const C = char(w), it = item(id, w), kit = it?.fits === 'kit' || it?.fits === 'npc';\n", "    if (esPelo(id, w)) return {s: 'safe', code: ''};\n    const C = char(w), it = item(id, w), kit = it?.fits === 'kit' || it?.fits === 'npc';\n")
cambia(B, "if (engine() && !o.slot && o.pieces.length) blocking", "if (engine() && !o.slot && o.pieces.length && !cabello(w).solo) blocking")
cambia(B, "    if (!o.pieces.length) { publish(w, null); return null; }\n    const slot", "    if (!o.pieces.length || cabello(w).solo) { publish(w, null); return null; }\n    const slot")
cambia(B, "const kits = o.pieces.map(p => [p.id, stateOf(p, w)])", "const kits = o.pieces.filter(p => !esPelo(p.id, w)).map(p => [p.id, stateOf(p, w)])")
cambia(B, "    if (!o.slot) return done({ok: false, code: 'no_slot'});", """    const pelos = cabello(w);
    if (pelos.solo) { try { host.ponPelo(w, pelos.ids); } catch { return done({ok: false, code: 'stage_failed'}); } return done({ok: true, code: ''}); }
    if (!o.slot) return done({ok: false, code: 'no_slot'});""")
cambia(B, "try { host.stageSlot(w, o.slot, target(w), opts); }", "try { host.stageSlot(w, o.slot, target(w), opts); host.ponPelo?.(w, pelos.ids); }")
cambia(B, "return {mount, apply,", "return {cabello, mount, apply,")
I = 'ui/wardrobe/index.js'
cambia(I, "    const pick = o.slot && slots.some(", "    const cab = ctx.builder.cabello(who);\n    const pick = o.slot && slots.some(")
cambia(I, "      ${slots.length ? `<label class=\"wdx-field\"><span>Outfit slot", """      ${cab.ids.length ? `<p class="wdx-fine" data-no-i18n>${icon('check')}<span>El pelo se guarda en Barbería y se verá en todos los atuendos de ${WHO_NAME[who]}.</span></p>` : ''}
      ${cab.solo ? '' : slots.length ? `<label class="wdx-field"><span>Outfit slot""")
cambia(I, "const ok = slots.length && !counts.refused;", "const ok = cab.solo || slots.length && !counts.refused;")
cambia(I, "  if (!me || !slot) return;\n  const go", "  const solo = ctx.builder.cabello(who).solo;\n  if (!me || !slot && !solo) return;\n  const go")
cambia(I, "  if (ctx.store.outfit(who).slot !== slot) ctx.builder.apply({type: 'slot', slot, who});\n  const number", "  if (!solo && ctx.store.outfit(who).slot !== slot) ctx.builder.apply({type: 'slot', slot, who});\n  const number")
cambia(I, "    const text = ctx.t('It’s in outfit {0} now. Press Save edits to this save to write it.', number);", "    const text = solo ? 'El pelo quedó elegido en Barbería. Falta guardar los cambios en la partida.' : ctx.t('It’s in outfit {0} now. Press Save edits to this save to write it.', number);")
cambia('ui/wardrobe/data.js', "    it = {id, who, name: x.n,", """    const [, es, col] = /^(.*?)(?: \\(([^()]*)\\))?$/.exec(local.names?.[id] || '') || [];      // el nombre y el color en español, si los hay
    it = {id, who, name: es || x.n || (n => n && (host.T?.(n) || n))(x.c === 'hair' && host.pelo?.(who, id)?.nombre) || x.n,""")
cambia('ui/wardrobe/data.js', "      colour: {name: x.cn || '',", "      colour: {name: col || x.cn || '',")
cambia('ui/wardrobe/data.js', "      for (const w of Object.keys(L)) L[w]?.prep.clear();                   // the search reads the new names", "      for (const w of Object.keys(L)) { L[w]?.prep.clear(); L[w]?.built.clear(); }")
cambia('ui/app.js', "      stageSlot: (who, slot, target, opts) => {", """      pelo: (who, id) => window.TallerPelo.busca(S.items[file()]?.barber, who, id),
      ponPelo: (who, ids) => { const f = file(); if (!f) return;
        window.TallerPelo.pon(draftOf(f), S.items[f]?.barber, who, ids, NW3.cabello || [], (k, id) => bbSetPick(f, who, k, id)); NW3.cabello = [...ids];
        const v = NW3.vista;
        if (v && v.file === f && v.who === who) { for (const [k, de] of [['colour', 'style'], ['beardColour', 'beard']]) if (v.pelo[k] && ids.includes(v.pelo[de])) bbSetPick(f, who, k, v.pelo[k]); NW3.vista = null; }
        wdRender(false); },
      tonoPelo: who => { const f = file(), v = NW3.vista; return f ? window.TallerPelo.tono(v && v.file === f && v.who === who ? {barber: {[who]: v.pelo}} : draftOf(f), S.items[f]?.barber, who) : null; },
      stageSlot: (who, slot, target, opts) => {""")
cambia('ui/app.js', "      takeEdit: () => { const e = NW3.edit, f = file(); NW3.edit = null;", "      takeEdit: () => { const e = NW3.edit, f = file(), l = NW3.look; NW3.edit = null; NW3.cabello = []; NW3.look = null;\n        if (e) NW3.vista = null;\n        if (e && l && l.file === f && l.who === e.who && l.slot === e.slot) {      // Ver en 3D: el look se prueba en el editor; no queda en los cambios hasta que lo guardes desde ahí\n          NW3.vista = l;\n          return {who: l.who, slot: l.slot, label: l.label, flag: 0, allowUnwritten: false, kits: [...l.kits.map(k => [...k]), ...[l.pelo.style, l.pelo.beard].filter(Boolean).map(id => [id, '44e21c90'])]};\n        }")
cambia('ui/app.js', "        return t?.kits?.length ? {who: e.who, slot: e.slot,", "        if (t?.kits?.length) NW3.cabello = window.TallerPelo.elegidas(draftOf(f), e.who);\n        return t?.kits?.length ? {who: e.who, slot: e.slot,")
cambia('ui/app.js', "kits: t.kits.map(k => [k[0], k[1]])} : null; },", "kits: [...t.kits.map(k => [k[0], k[1]]), ...NW3.cabello.map(id => [id, '44e21c90'])]} : null; },")
# el color de pelo y de barba elegido en Barbería, también en el 3D (aproximado, con las muestras de Save Garage)
H = 'ui/wardrobe/viewer-hair.js'
cambia(H, "sgMinPx: {value: 1}};", "sgMinPx: {value: 1}, ...Object.fromEntries(['sgPelo0', 'sgPelo1', 'sgBarba0', 'sgBarba1'].map(k => [k, {value: new THREE.Vector4(0, 0, 0, 0)}]))};")
cambia(H, "sgHasOcc: {value: 0}, sgLodWidth", "sgHasOcc: {value: 0}, sgParte: {value: 0}, sgMedia: {value: 0.05}, sgLodWidth")
cambia(H, "uniform float sgStochastic; uniform float sgSeed;\n", "uniform float sgStochastic; uniform float sgSeed;\nuniform vec4 sgPelo0; uniform vec4 sgPelo1; uniform vec4 sgBarba0; uniform vec4 sgBarba1; uniform float sgParte; uniform float sgMedia;\n")
cambia(H, "  vec3 outC = (sgAmbient", """  vec4 t0 = sgParte > 1.5 ? sgBarba0 : sgPelo0, t1 = sgParte > 1.5 ? sgBarba1 : sgPelo1;
  if (sgParte > 0.5 && t0.a > 0.5) col = mix(t0.rgb, t1.rgb, smoothstep(0.25, 0.85, vT)) * clamp(dot(vCol, vec3(0.2126, 0.7152, 0.0722)) / max(1e-4, sgMedia), 0.45, 1.9);
  vec3 outC = (sgAmbient""")
cambia(H, "  mesh.material.uniforms.sgHasOcc.value = O ? 1 : 0;", """  mesh.material.uniforms.sgHasOcc.value = O ? 1 : 0;
  mesh.material.uniforms.sgParte.value = slot === 'hair' ? 1 : slot === 'beard' ? 2 : 0;
  if (col) { let l = 0, n = 0; for (let i = 0; i < col.count; i += 13, n++) l += 0.2126 * col.getX(i) + 0.7152 * col.getY(i) + 0.0722 * col.getZ(i); mesh.material.uniforms.sgMedia.value = Math.max(1e-4, l / Math.max(1, n)); }""")
V = 'ui/wardrobe/viewer.js'
cambia(V, "  function afterChange() {\n", """  function ponTono() {
    if (!hairShared || !M?.THREE) return;
    let t = null;
    try { t = host.tonoPelo?.(who) || null; } catch { t = null; }
    for (const [k, par] of [['sgPelo', t?.pelo], ['sgBarba', t?.barba]]) for (const i of [0, 1]) {
      const c = par && new M.THREE.Color(par[i]);
      if (c) hairShared[k + i].value.set(c.r, c.g, c.b, 1); else hairShared[k + i].value.set(0, 0, 0, 0);
    }
  }
  function afterChange() {
    ponTono();
""")
cambia(V, "  function onHostUpdate() {\n", "  function onHostUpdate() {\n    ponTono(); view?.render?.();\n")
cambia(V, "      emit('viewer:ready', {who});", "      ponTono();\n      emit('viewer:ready', {who});")
# con tacones, el pie se dobla para seguir la plantilla del zapato (el zapato trae sus huesos MH_*_HiToe ya en alto) y los dedos quedan planos
cambia(V, "      v.setStance(key ? M.St.STANCES[who][key] : null, false);", "      v.setStance(conTacon(v, key ? M.St.STANCES[who][key] : null), false);")
cambia(V, "  function pose(force = false) {\n", """  function conTacon(v, st) {
    const {THREE} = M, R = v.base.rest, nuevo = {}, tacon = {};
    const q = r => (r ? new THREE.Quaternion().fromArray(r).normalize() : new THREE.Quaternion());
    for (const s of v.slots.values()) if (!s.hidden) for (const b of s.root.userData.sgGrafted || []) {
      const l = (/^MH_([LR])_HiToe$/.exec(b.name) || [])[1], pie = `SKEL_${l}_Foot`, dedo = `SKEL_${l}_Toe0`, d = R.get(dedo), p = d && b.userData.sgRest?.[0]?.clone().lerp(d[0], 0.25);     // un cuarto menos: el grueso de la suela
      if (!l || !p || !d || !R.get(pie) || b.parent?.name !== pie || p.angleTo(d[0]) < 0.1) continue;
      const H = new THREE.Quaternion().setFromUnitVectors(d[0].clone().normalize(), p.clone().normalize()), I = H.clone().invert();
      tacon[pie] = I;
      nuevo[pie] = {...st?.bones?.[pie], r: q(st?.bones?.[pie]?.r).multiply(H).toArray()};
      nuevo[dedo] = {r: d[1].clone().invert().multiply(I).multiply(d[1]).multiply(q(st?.bones?.[dedo]?.r)).toArray(), t: p.clone().applyQuaternion(I).sub(d[0]).toArray()};
    }
    return Object.keys(nuevo).length ? {...st, bones: {...st?.bones, ...nuevo}, tacon} : st;
  }
  function pose(force = false) {
""")
cambia('ui/viewer3d.js', "      if (y && Array.isArray(y.r) && y.r.length === 4) b.quaternion.multiply(q.fromArray(y.r).normalize());\n", """      if (y && Array.isArray(y.r) && y.r.length === 4) b.quaternion.multiply(q.fromArray(y.r).normalize());
      const h = this.base.stance?.tacon?.[b.parent?.name];
      if (h) { b.position.applyQuaternion(h); b.quaternion.premultiply(h); }
""")
# una pieza que se quita mientras se calcula qué tapa a qué ya no saca el aviso de error del editor
cambia(V, "      const g = it.m.geometry, key = `", "      if ([it.m, ...outers].some(m => !m.geometry?.getAttribute('position'))) { put(it.m, null); continue; }\n      const g = it.m.geometry, key = `")
# ropa sobre ropa: el visor manda cada prenda 6 mm detrás de la que la tapa, y no alcanza: la blusa de Kaoru asomaba por la manga
# del saco. Cuando una prenda de arriba tapa a otra, todo lo que va debajo (también pantalón, ropa interior y piel, que no
# tienen relación escrita con ella) se va otros 12 mm atrás por nivel; así entre esas capas nada cambia
cambia(V, "    for (const x of list) x.U.sgInset.value = Math.min(INSET_MAX, x.up * INSET);\n", """    const parte = new Map();
    for (const [k, s] of v.slots) parte.set(s.root.userData.sgU, (k === 'preview' ? (pv?.id ? itemOf(pv.id) : null) : slots.get(k.replace(/#hd$/, ''))?.item)?.part || '');
    const ropa = list.filter(x => /^(top|bottom)$/.test(parte.get(x.U)));
    for (const x of ropa) x.alto = 0;
    for (let n = 0; n < ropa.length; n++) for (const a of ropa) for (const b of ropa) if (a !== b && parte.get(a.U) === 'top' && covers(a, b.layer) && !covers(b, a.layer)) a.alto = Math.min(3, Math.max(a.alto, b.alto + 1));
    const alto = Math.max(0, ...ropa.map(x => x.alto)), PASO = 0.012;
    // el pantalón sobresale hasta 2 cm de la camisa que lleva encima: un paso más para él y para lo que va debajo
    const mas = ropa.some(b => parte.get(b.U) === 'bottom' && b.alto < alto) ? PASO : 0;
    for (const x of list) x.U.sgInset.value = Math.min(INSET_MAX, x.up * INSET) + PASO * (x.alto != null ? alto - x.alto : x.up > 0 ? alto : 0) + (x.alto != null ? (parte.get(x.U) === 'bottom' ? mas : 0) : x.up > 0 ? mas : 0);
""")
cambia(V, "u.value = up < 0 ? 0 : Math.min(INSET_MAX, (up + 1) * INSET);", "u.value = (up < 0 ? 0 : Math.min(INSET_MAX, (up + 1) * INSET)) + PASO * alto + mas;")
# con esa separación ya no hace falta quitar pedacitos de camisa o pantalón que parecen tapados: dejaba huecos junto a la solapa
# y en la cintura, por donde se veía el interior del saco. En la piel, el calzado y lo demás sigue igual
cambia(V, "    const pieces = [...v.slots.values()].filter(x => !x.hidden && x.layer).map(x => ({layer: x.layer,", "    const parte = k => (k === 'preview' ? (pv?.id ? itemOf(pv.id) : null) : slots.get(k.replace(/#hd$/, ''))?.item)?.part || '';\n    const pieces = [...v.slots].filter(([, x]) => !x.hidden && x.layer).map(([k, x]) => ({ropa: /^(top|bottom)$/.test(parte(k)), layer: x.layer,")
cambia(V, "      if (!outers.length) { put(it.m, null); continue; }", "      if (!outers.length || it.self?.ropa) { put(it.m, null); continue; }")
# la camisa le quitaba al pantalón una franja más abajo de donde ella termina y quedaba un hueco: ahora solo se oculta lo que
# de verdad queda arriba de la orilla de la prenda (medida alrededor del cuerpo, sin contar las mangas)
cambia(V, "if (view?.base) { view.cull(false); layering(); coverSoon(); }", "if (view?.base) { for (const [k, s] of view.slots) s.parte = (k === 'preview' ? (pv?.id ? itemOf(pv.id) : null) : slots.get(k.replace(/#hd$/, ''))?.item)?.part || ''; view.cull(false); layering(); coverSoon(); }")
cambia('ui/viewer3d.js', "        const r = reg ? i => Math.round(reg.getX(i) * 255) : () => 0;", """        const r = reg ? i => Math.round(reg.getX(i) * 255) : () => 0;
        const encima = own.parte === 'bottom' && masks.length ? owners.filter(x => x !== own && x.root && (x.hides || []).some(h => Array.isArray(h) && h[0] === layer)) : [];
        const orillas = encima.length && encima.every(x => x.parte === 'top') ? encima.map(x => orillaDe(x.root)) : null;
        const pos = orillas && g.getAttribute('position'), me = o.matrixWorld.elements;
        const bajo = i => {
          const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), X = me[0] * x + me[4] * y + me[8] * z + me[12], Y = me[1] * x + me[5] * y + me[9] * z + me[13], Z = me[2] * x + me[6] * y + me[10] * z + me[14];
          return orillas.every(q => Y < q[giroDe(X, Z)]);
        };""")
cambia('ui/viewer3d.js', "if (masks.length && hide[r(a)] && hide[r(b)] && hide[r(c)]) {", "if (masks.length && hide[r(a)] && hide[r(b)] && hide[r(c)] && !(orillas && (bajo(a) || bajo(b) || bajo(c)))) {")
cambia('ui/viewer3d.js', "function maskBits(mask) {", """const GIROS = 36;
const giroDe = (x, z) => Math.min(GIROS - 1, Math.floor((Math.atan2(x, z) / Math.PI + 1) / 2 * GIROS));
// la orilla de abajo de una prenda, por cada gajo alrededor del cuerpo; donde no hay tela, no tapa nada
function orillaDe(root) {
  const q = new Float32Array(GIROS).fill(Infinity);
  root.updateMatrixWorld(true);
  for (const o of meshesOf(root)) {
    const p = o.geometry?.getAttribute('position'), e = o.matrixWorld.elements;
    if (!p) continue;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), X = e[0] * x + e[4] * y + e[8] * z + e[12], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      if (Math.abs(X) > 0.24) continue;
      const k = giroDe(X, Z), Y = e[1] * x + e[5] * y + e[9] * z + e[13];
      if (Y < q[k]) q[k] = Y;
    }
  }
  return q;
}
function maskBits(mask) {""")
# autos: las lámparas del estudio dejaban blancas las caras planas (el estribo del Schafter); el brillo del barniz lleva tope
cambia('ui/viewer3d.js', "          p.userData.sgPaint = true;\n", """          p.userData.sgPaint = true;
          p.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
#ifdef USE_CLEARCOAT
  clearcoatSpecularDirect = min( clearcoatSpecularDirect, vec3( 0.18 ) );
  clearcoatSpecularIndirect = min( clearcoatSpecularIndirect, vec3( 0.18 ) );
#endif`); };
          p.customProgramCacheKey = () => 'barniz-tope';
""")
# los nombres de las prendas en español también en la ventana Escribir
# peinados que traen diadema o paliacate: el visor acomodaba solo los mechones con la postura; el adorno va con la cabeza igual que el pelo
cambia('ui/wardrobe/viewer.js', "      if (strands) r.traverse(o => { if (o.userData?.sgHair", """      if (strands) r.traverse(o => {
        if (!o.isMesh || o.userData?.sgHair) return;
        const m0 = o.userData.sgHome || (o.userData.sgHome = o.matrix.clone()), x = home.clone(), up = [];
        for (let p = o.parent; p && p !== r; p = p.parent) up.unshift(p.matrix);
        for (const y of up) x.multiply(y);
        o.matrix.copy(m0);
        if (stance.follow) o.matrix.premultiply(x.clone().invert().multiply(stance.follow).multiply(x));
        o.matrix.decompose(o.position, o.quaternion, o.scale);
        o.updateMatrixWorld(true);
      });
      if (strands) r.traverse(o => { if (o.userData?.sgHair""")
# "Modificar en 3D": el atuendo elegido entra antes de vestir al personaje; si no, primero salía (y se descargaba) el de la vez anterior
cambia('ui/wardrobe/index.js', 'async function openEdit(ctx) {', 'async function openEdit(ctx, antes) {')
cambia('ui/wardrobe/index.js', 'if (ctx.store.get().who !== e.who) await setWho(ctx, e.who);', 'if (antes) ctx.store.set({who: e.who}); else if (ctx.store.get().who !== e.who) await setWho(ctx, e.who);')
cambia('ui/wardrobe/index.js', '  await setWho(ctx, ctx.store.get().who || who0);', '  await openEdit(ctx, true);\n  await setWho(ctx, ctx.store.get().who || who0);')
cambia('ui/wardrobe/index.js', "name: ctx.data?.item?.(id, who)?.name || ''}", "name: ctx.nombres?.[id] || ctx.data?.item?.(id, who)?.name || ''}")
cambia('ui/wardrobe/index.js', '    const d = ctx.builder.diff(who), check = me.ui.check[who]', '''    const d = ctx.builder.diff(who);
    try { ctx.nombres = await ctx.data.names([...d.added, ...d.removed, ...d.changed.map(c => c.id), ...o.pieces.map(p => p.id)], who); } catch { ctx.nombres = null; }
    if (!dlg.open || current !== me) return;
    const check = me.ui.check[who]''')
cambia('ui/index.html', '<title>Save Garage: GTA VI save editor for PS5 and Xbox</title>', '<title>Taller de Partidas</title>')
cambia('ui/index.html', '<img src="art/wordmark.svg" alt="Save Garage" width="182" height="30">',
       '<img src="taller-logo.svg" alt="Taller de Partidas" width="214" height="30">')
cambia('ui/index.html', '  <script defer src="i18n.js"></script>',
       '  <link rel="stylesheet" href="taller.css">\n  <script defer src="i18n.js"></script>\n  <script defer src="taller.js"></script>\n  <script defer src="looks-listos.js"></script>\n  <script defer src="pelo-barberia.js"></script>\n  <script defer src="guia.js"></script>\n  <script defer src="por-confirmar.js"></script>\n  <script defer src="mi-ps5.js"></script>')
cambia('ui/index.html', '  <footer class="foot">\n', '''  <footer class="foot">
    <p class="credit" data-no-i18n><strong>Taller de Partidas es una versión modificada de Save Garage, no la oficial.</strong> NotHGM no la hace, no la revisa ni le da soporte.<br>
    <a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener">Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)</a></p>
''')
for f in ('taller.css', 'taller.js', 'mi-ps5.js', 'looks-listos.js', 'pelo-barberia.js', 'por-confirmar.js', 'taller-logo.svg'):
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

# textos que la traducción de Save Garage todavía deja en inglés; si un día los traduce, gana la suya
p = sal / 'ui/i18n/es.json'
es = json.loads(p.read_text('utf-8'))
for k, v in json.loads((AQUI / 'herramientas/es-extra.json').read_text('utf-8')).items():
    es.setdefault(k, v)
p.write_text(json.dumps(es, ensure_ascii=False, separators=(',', ':')), 'utf-8')
