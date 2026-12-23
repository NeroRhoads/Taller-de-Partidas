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
cambia('ui/index.html', '<title>Save Garage</title>', '<title>Taller de Partidas</title>')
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
