// Taller de Partidas: "Mi PS5", una sola pantalla para preparar la consola, abrir una partida y regresarla.
// Parte de una versión modificada de Save Garage (no la oficial). Habla con /api/taller/ (python/consola.py).
(() => {
  'use strict';
  const h = (t, p = {}, ...hijos) => {
    const e = document.createElement(t);
    for (const [k, v] of Object.entries(p)) {
      if (k === 'clase') e.className = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else if (typeof v === 'boolean') e[k] = v;
      else if (v != null) e.setAttribute(k, v);
    }
    for (const x of hijos.flat()) if (x != null && x !== false) e.append(x);
    return e;
  };
  async function pide(ruta, cuerpo) {
    let r;
    try {
      r = await fetch(ruta, cuerpo === undefined ? {cache: 'no-store'}
        : {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(cuerpo)});
    } catch { throw {mensaje: 'La app no respondió. Ciérrala y vuelve a abrirla.'}; }
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw {codigo: j.error, mensaje: j.mensaje || 'No se pudo completar.', detalle: [j.error, j.detalle || j.detail].filter(Boolean).join(': ')};
    return j;
  }
  const espera = ms => new Promise(s => setTimeout(s, ms));
  /** Sigue el trabajo del motor (descifrar o cifrar) hasta que termina. */
  async function trabajo(tipo) {
    for (;;) {
      await espera(700);
      const s = await pide('/api/state'), j = s.job || {};
      if (j.kind !== tipo) throw {mensaje: 'El trabajo se interrumpió.'};
      if (j.status === 'running') continue;
      if (j.status === 'done') return s;
      const e = j.error || {}, c = e.code || e.error || 'error';
      throw {mensaje: tipo === 'enc-open' ? 'Tu PS5 no pudo descifrar la partida. Revisa que el asistente siga corriendo.' : 'Tu PS5 no pudo cifrar la partida. No se subió nada.',
        detalle: [c, e.detail].filter(Boolean).join(': ')};
    }
  }
  const fecha = s => new Date(s * 1000).toLocaleString('es-MX', {dateStyle: 'medium', timeStyle: 'short'});
  const nombre = n => n === 'sdimg_sce_sdmemory' ? 'Autoguardado' : 'Guardado manual ' + (Number(n.slice(-4)) + 1);
  const sinGuardar = () => !!document.querySelector('[data-act="save"]:not([disabled])');

  let E = null, lista = null, revision = null, ocupado = '', aviso = null, cambiar = false, cerrado = false;
  const caja = h('div', {clase: 'mp-caja'});
  const dlg = h('dialog', {clase: 'mp', 'aria-labelledby': 'mp-t', 'data-no-i18n': ''}, caja);
  const abre = h('button', {clase: 'mp-abre', type: 'button', 'data-no-i18n': '', onclick: () => mostrar()}, 'Mi PS5: abrir o regresar una partida');
  dlg.addEventListener('cancel', e => { if (ocupado) e.preventDefault(); });

  async function hacer(texto, fn) {
    if (ocupado) return;
    ocupado = texto; aviso = null; pinta();
    try { await fn(); } catch (e) { aviso = {mal: true, texto: e.mensaje || String(e), detalle: e.detalle}; }
    try { E = await pide('/api/taller/estado'); } catch { /* se queda el anterior */ }
    ocupado = ''; pinta();
  }
  const boton = (t, fn, clase = '') => h('button', {clase: 'mp-b ' + clase, type: 'button', disabled: !!ocupado, onclick: fn}, t);

  const bien = () => !!revision && revision.archivos.ok && revision.asistente.ok && revision.claves.ok;
  function preparar() {
    const ip = h('input', {id: 'mp-ip', type: 'text', inputmode: 'decimal', autocomplete: 'off', placeholder: '192.168.1.50', value: E.host});
    const pto = h('input', {id: 'mp-pto', type: 'text', inputmode: 'numeric', autocomplete: 'off', value: String(E.puerto)});
    const va = () => {
      const host = ip.value.trim(), puerto = Number(pto.value);
      E.host = host; E.puerto = pto.value;
      hacer('Revisando tu PS5…', async () => {
        revision = await pide('/api/taller/preparar', {host, puerto});
        cambiar = true;                 // se queda aquí para que se vean las palomitas; sigue con Continuar
        if (bien()) lista = null;
      });
    };
    const fila = (t, r) => h('li', {clase: r ? (r.ok ? 'mp-si' : 'mp-no') : ''}, h('strong', {}, t),
      r && !r.ok && h('span', {}, r.mensaje), r && !r.ok && r.detalle && h('small', {}, r.detalle));
    const r = revision || {};
    return h('section', {}, h('h3', {}, 'Prepara tu PS5'),
      h('p', {}, 'Con el jailbreak activo, abre en tu consola PS5 Web File Manager y manda el asistente de GarlicTransfer. Esto se configura una vez; los dos programas hay que abrirlos cada vez que reinicies la consola.'),
      h('div', {clase: 'mp-datos'}, h('label', {for: 'mp-ip'}, 'Dirección IP de la PS5', ip), h('label', {for: 'mp-pto'}, 'Puerto del administrador', pto)),
      h('ul', {clase: 'mp-rev'}, fila('Administrador de archivos', r.archivos), fila('Asistente de GarlicTransfer', r.asistente), fila('Archivo de claves', r.claves)),
      bien() && h('p', {clase: 'mp-aviso'}, 'Todo listo. Tu PS5 quedó guardada.'),
      boton(revision ? 'Revisar otra vez' : 'Revisar mi PS5', va, bien() ? '' : 'mp-1'),
      bien() ? boton('Continuar', () => { cambiar = false; pinta(); }, 'mp-1') : E.lista && boton('Volver', () => { cambiar = false; pinta(); }));
  }

  function elegir() {
    const abrir = p => hacer('Bajando y descifrando ' + nombre(p.nombre) + '…', async () => {
      await pide('/api/taller/abrir', {ruta: p.ruta});
      await trabajo('enc-open');
      location.reload();
      await espera(8000);
    });
    const varios = lista && new Set(lista.map(p => p.usuario + p.juego)).size > 1;
    return h('section', {}, h('h3', {}, 'Abre una partida'),
      h('p', {}, 'Cierra GTA VI antes de bajarla. Se guarda un respaldo del original en el teléfono.'),
      lista && h('ul', {clase: 'mp-lista'}, lista.map(p => h('li', {}, h('button', {type: 'button', disabled: !!ocupado, onclick: () => abrir(p)},
        h('strong', {}, nombre(p.nombre)), h('span', {}, fecha(p.fecha) + (varios ? ' · usuario ' + p.usuario + ' · ' + p.juego : '')))))),
      boton(lista ? 'Actualizar la lista' : 'Buscar mis partidas', () => hacer('Buscando partidas en tu PS5…', async () => { lista = (await pide('/api/taller/partidas', {})).partidas; }), lista ? '' : 'mp-1'));
  }

  function regresar() {
    if (!E.nombre || !E.conOrigen) return h('section', {}, h('h3', {}, 'Hay una partida abierta'),
      h('p', {}, 'No se bajó con esta pantalla, así que no puedo regresarla directo. Para usar la lista de tu PS5, cierra antes ese archivo. Sus cambios guardados se quedan en el teléfono.'),
      boton('Cerrar ese archivo', cerrar));
    const listo = h('input', {type: 'checkbox', id: 'mp-ok', onchange: () => { sube.disabled = !listo.checked || !!ocupado; }});
    const sube = boton('Subir a mi PS5', () => {
      if (sinGuardar()) { aviso = {mal: true, texto: 'Tienes cambios sin guardar. Cierra esta ventana, toca "Guardar los cambios en esta partida" y vuelve.'}; pinta(); return; }
      hacer('Cifrando en tu PS5…', async () => {
        if (!E.cifrada) {
          await pide('/api/local-enc/export', {selectionId: E.selectionId, account: null});
          await trabajo('enc-export');
        }
        ocupado = 'Respaldando, subiendo y comprobando… No cierres la app.'; pinta();
        await pide('/api/taller/subir', {selectionId: E.selectionId});
        aviso = {texto: 'Listo: ' + nombre(E.nombre) + ' ya está en tu PS5 y comprobé que quedó idéntica. Abre el juego y cárgala.'};
      });
    }, 'mp-1');
    sube.disabled = true;
    return h('section', {}, h('h3', {}, 'Regresa ' + nombre(E.nombre) + ' a tu PS5'),
      h('p', {}, 'Se cifra con los cambios que ya guardaste, se respalda lo que hay en la consola y luego se reemplaza. Si la partida cambió en la consola, no se sube nada.'),
      h('label', {clase: 'mp-check', for: 'mp-ok'}, listo, 'Ya cerré GTA VI por completo'), sube, boton('Cerrar esta partida', cerrar));
  }
  const cerrar = () => {
    if (sinGuardar() && !confirm('Tienes cambios sin guardar. ¿Cerrar de todos modos?')) return;
    hacer('Cerrando…', async () => { await pide('/api/local-close', {selectionId: E.selectionId}); location.reload(); await espera(8000); });
  };

  function respaldos() {
    if (!E.respaldos.length || !E.lista) return null;
    const vuelve = r => {
      if (!confirm('¿Poner en la PS5 ' + nombre(r.nombre) + ' como estaba el ' + fecha(r.fecha) + '? Reemplaza la que está ahora, que también se respalda. Cierra GTA VI antes.')) return;
      hacer('Restaurando y comprobando… No cierres la app.', async () => {
        await pide('/api/taller/restaurar', {id: r.id});
        aviso = {texto: 'Listo: restauré ' + nombre(r.nombre) + ' en tu PS5.'};
      });
    };
    return h('details', {open: aviso?.mal && /respaldo de abajo/.test(aviso.texto)}, h('summary', {}, 'Respaldos en este teléfono (' + E.respaldos.length + ')'),
      h('ul', {clase: 'mp-lista'}, E.respaldos.map(r => h('li', {}, h('button', {type: 'button', disabled: !!ocupado, onclick: () => vuelve(r)},
        h('strong', {}, nombre(r.nombre)), h('span', {}, 'Copia del ' + fecha(r.fecha) + ' · usuario ' + r.usuario + ' · tocar para restaurar'))))));
  }

  function pinta() {
    if (!E) return;
    const cuerpo = !E.lista || cambiar ? preparar() : E.hayAbierta ? regresar() : elegir();
    caja.replaceChildren(
      h('header', {}, h('h2', {id: 'mp-t'}, 'Mi PS5'), h('button', {clase: 'mp-x', type: 'button', disabled: !!ocupado, 'aria-label': 'Cerrar', onclick: () => dlg.close()}, '✕')),
      h('div', {role: 'status', 'aria-live': 'polite'}, ocupado && h('p', {clase: 'mp-va'}, ocupado),
        aviso && h('p', {clase: aviso.mal ? 'mp-aviso mp-mal' : 'mp-aviso'}, aviso.texto, aviso.detalle && h('small', {}, aviso.detalle))),
      cuerpo, ...[respaldos()].filter(Boolean),
      ...(E.lista && !cambiar ? [h('p', {clase: 'mp-pie'}, 'PS5 en ' + E.host + ' ', h('button', {type: 'button', clase: 'mp-liga', disabled: !!ocupado, onclick: () => { cambiar = true; revision = null; pinta(); }}, 'Cambiar o revisar'))] : []));
  }
  async function mostrar() {
    try { E = await pide('/api/taller/estado'); } catch { return; }
    if (E.practica) return;
    pinta();
    if (!dlg.open) dlg.showModal();
  }
  async function inicio() {
    document.body.append(dlg);
    try { E = await pide('/api/taller/estado'); } catch { return; }
    if (E.practica) return;
    document.body.prepend(abre);
    if (!E.hayAbierta) mostrar();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', inicio); else inicio();
})();
