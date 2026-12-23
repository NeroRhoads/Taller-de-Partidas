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
  const nombre = n => /sce_sdmemory|memory\.dat/.test(n) ? 'Autoguardado' : 'Guardado manual ' + (Number(n.slice(-4)) + 1);
  const sinGuardar = () => !!document.querySelector('[data-act="save"]:not([disabled])');

  let E = null, lista = null, revision = null, ocupado = '', aviso = null, cambiar = false, cerrado = false;
  const caja = h('div', {clase: 'mp-caja'});
  const dlg = h('dialog', {clase: 'mp', 'aria-labelledby': 'mp-t', 'data-no-i18n': ''}, caja);
  const abre = h('button', {clase: 'mp-abre', type: 'button', 'data-no-i18n': '', onclick: () => mostrar()}, 'Mi PS5: abrir, subir o cerrar una partida');
  document.addEventListener('click', e => { if (e.target.closest?.('[data-mp-abrir]')) mostrar(); });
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

  /** En la práctica, sin nada abierto: otra copia de cualquiera de sus partidas. La original no se toca. */
  function practicar() {
    const abrir = id => hacer('Abriendo una copia…', async () => { await pide('/api/taller/practicar', {id}); location.reload(); await espera(8000); });
    const [una, ...otras] = E.copias;
    if (!una) return h('section', {}, h('h3', {}, 'Partida de práctica'),
      h('p', {}, 'Todavía no has abierto ninguna partida tuya en el modo normal, así que se usa una inventada.'),
      boton('Abrir la partida de práctica', () => abrir(''), 'mp-1'));
    return h('section', {}, h('h3', {}, 'Practicar con una copia'),
      h('p', {}, 'Tu última partida: ' + nombre(una.nombre) + ', del ' + fecha(una.fecha) + '. La copia empieza sin los cambios de la práctica anterior.'),
      boton('Abrir otra vez la copia de mi partida', () => abrir(una.id), 'mp-1'),
      otras.length ? h('details', {}, h('summary', {}, 'Copiar otra de mis partidas (' + otras.length + ')'),
        h('ul', {clase: 'mp-lista'}, otras.map(p => h('li', {}, h('button', {type: 'button', disabled: !!ocupado, onclick: () => abrir(p.id)},
          h('strong', {}, nombre(p.nombre)), h('span', {}, 'Del ' + fecha(p.fecha))))))) : null);
  }

  function elegir() {
    const abrir = p => hacer('Bajando y descifrando ' + nombre(p.nombre) + '…', async () => {
      await pide('/api/taller/abrir', {ruta: p.ruta});
      await trabajo('enc-open');
      await pide('/api/taller/copia-abierta', {}).catch(() => {});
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

  /** Lo que ya está en el teléfono: partidas editadas antes y archivos sueltos. Funciona sin la PS5. */
  function delTelefono() {
    const NOMBRES = /sdimg_SAVEDATASARC\d{4}|sdimg_sce_sdmemory|SARC\d{4}|memory\.dat/;
    const entra = async (ruta, cuerpo) => { await pide(ruta, cuerpo); location.reload(); await espera(8000); };
    const sube = (ruta, f) => fetch(ruta, {method: 'POST', headers: {'Content-Type': 'application/octet-stream'}, body: f}).then(async r => {
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw {mensaje: 'Ese archivo no se pudo abrir como partida de GTA VI.', detalle: [j.error, j.detail].filter(Boolean).join(': ')};
      return j;
    });
    const archivo = h('input', {type: 'file', class: 'mp-archivo', disabled: !!ocupado, onchange: () => {
      const f = archivo.files[0], n = f && (f.name.match(NOMBRES) || [])[0];
      if (!f) return;
      hacer('Abriendo ' + f.name + '…', async () => {
        if (!n) throw {mensaje: 'Elige un archivo que se llame como SARC0000, memory.dat o sdimg_SAVEDATASARC0000.'};
        if (n.startsWith('sdimg_')) {
          if (!E.lista) throw {mensaje: 'Ese archivo está cifrado. Para abrirlo, prepara antes tu PS5.'};
          const j = await sube('/api/local-enc/inspect?name=' + encodeURIComponent(n), f);
          await pide('/api/local-enc/open', {id: j.id, name: n});
          await trabajo('enc-open');
        } else await sube('/api/local-open?name=' + encodeURIComponent(n), f);
        location.reload(); await espera(8000);
      });
    }});
    return h('section', {}, h('h3', {}, 'En este teléfono'),
      E.guardadas.length ? h('details', {}, h('summary', {}, (E.practica ? 'Seguir una práctica que editaste (' : 'Seguir con una que ya editaste (') + E.guardadas.length + ')'),
        h('ul', {clase: 'mp-lista'}, E.guardadas.map(g => h('li', {}, h('button', {type: 'button', disabled: !!ocupado,
          onclick: () => hacer('Abriendo…', () => entra('/api/local-reopen', {id: g.id}))},
          h('strong', {}, nombre(g.name)), h('span', {}, 'Editada el ' + fecha(g.modified))))))) : null,
      h('label', {clase: 'mp-b mp-elige'}, 'Abrir un archivo', archivo));
  }

  /** Copias en Descargas: la descifrada (para la laptop) y la cifrada (para ponerla a mano en la consola). */
  function copias() {
    const baja = (href, n) => h('a', {href, download: n}).click();
    const revisa = fn => () => {
      if (sinGuardar()) { aviso = {mal: true, texto: 'Tienes cambios sin guardar. Cierra esta ventana, guárdalos y vuelve.'}; pinta(); return; }
      fn();
    };
    return h('details', {}, h('summary', {}, 'Guardar una copia en Descargas'), h('div', {clase: 'mp-copias'},
      boton('Copia para la laptop (' + E.archivo + ')', revisa(() => baja('/api/local-file?selectionId=' + encodeURIComponent(E.selectionId), E.archivo))),
      E.nombre && E.lista && boton('Copia cifrada para la consola', revisa(() => hacer('Cifrando en tu PS5…', async () => {
        if (!E.cifrada) { await pide('/api/local-enc/export', {selectionId: E.selectionId, account: null}); await trabajo('enc-export'); }
        baja('/api/local-enc/download?selectionId=' + encodeURIComponent(E.selectionId), E.nombre);
      })))));
  }

  function regresar() {
    if (!E.nombre || !E.conOrigen) return h('section', {}, h('h3', {}, 'Hay una partida abierta'),
      h('p', {}, E.practica ? 'En el modo de práctica no se usa la consola. Puedes guardar una copia o cerrarla para abrir otra.'
        : 'No se bajó con esta pantalla, así que no puedo subirla directo. Puedes guardar una copia, o cerrarla para usar la lista de tu PS5. Los cambios que ya guardaste se quedan en el teléfono.'),
      copias(), boton('Cerrar esta partida', cerrar));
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
      h('label', {clase: 'mp-check', for: 'mp-ok'}, listo, 'Ya cerré GTA VI por completo'), sube, copias(), boton('Cerrar esta partida', cerrar));
  }
  const cerrar = () => {
    if (sinGuardar() && !confirm('Tienes cambios sin guardar. ¿Cerrar de todos modos?')) return;
    hacer('Cerrando…', async () => { await pide('/api/local-close', {selectionId: E.selectionId}); location.reload(); await espera(8000); });
  };

  function respaldos() {
    if (!E.respaldos.length || !E.lista || E.practica) return null;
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

  /** Copias automáticas a la laptop. Es un extra: si falla, lo demás sigue igual. */
  let laptopAbierta = false, lapIp = '', lapCod = '';
  function enviarLaptop() {
    if (E.practica || !E.laptop) return null;
    const L = E.laptop;
    const d = h('details', {open: laptopAbierta, ontoggle: () => { laptopAbierta = d.open; }},
      h('summary', {}, L.activa ? 'Copias a mi laptop: ' + (L.pendientes ? L.pendientes + ' en espera' : 'al día') : 'Enviar copias a mi laptop'));
    if (L.activa) {
      d.append(h('div', {clase: 'mp-copias'},
        h('p', {}, 'Cada vez que bajas o subes una partida, se manda una copia a ' + L.host + '. Si la laptop está apagada, espera aquí y se manda después, con la app abierta.'),
        L.pendientes && L.error ? h('p', {}, L.error) : null,
        L.pendientes ? boton('Mandar ahora', () => hacer('Mandando copias a tu laptop…', async () => {
          const r = await pide('/api/taller/laptop-enviar', {});
          aviso = r.pendientes ? {mal: true, texto: r.error || 'Quedaron copias en espera.'} : {texto: 'Listo: tu laptop ya tiene todas las copias.'};
        })) : null,
        boton('Dejar de enviar', () => {
          if (confirm('¿Dejar de enviar copias a la laptop? Las que están en espera ya no se mandan. Tus respaldos del teléfono se quedan.')) hacer('Quitando…', () => pide('/api/taller/laptop-olvidar', {}));
        })));
    } else {
      const ip = h('input', {id: 'mp-lip', type: 'text', inputmode: 'decimal', autocomplete: 'off', placeholder: '192.168.1.20', value: lapIp, oninput: () => { lapIp = ip.value; }});
      const cod = h('input', {id: 'mp-lcod', type: 'text', autocomplete: 'off', autocapitalize: 'characters', spellcheck: 'false', placeholder: 'ABCD-EFGH-JKLM', value: lapCod, oninput: () => { lapCod = cod.value; }});
      d.append(h('div', {clase: 'mp-copias'},
        h('p', {}, 'Abre el receptor en tu laptop y escribe aquí la dirección y el código que muestra. Van por el Wi-Fi de tu casa, sin internet.'),
        h('div', {clase: 'mp-datos mp-lap'}, h('label', {for: 'mp-lip'}, 'Dirección de la laptop', ip), h('label', {for: 'mp-lcod'}, 'Código', cod)),
        boton('Conectar con mi laptop', () => {
          const datos = {host: ip.value.trim(), codigo: cod.value};
          hacer('Buscando tu laptop…', async () => {
            await pide('/api/taller/laptop-conectar', datos);
            lapCod = '';
            aviso = {texto: 'Listo: las copias se mandarán solas a tu laptop.'};
          });
        })));
    }
    return d;
  }

  function pinta() {
    if (!E) return;
    const cuerpo = E.practica ? (E.hayAbierta ? regresar() : practicar()) : !E.lista || cambiar ? preparar() : E.hayAbierta ? regresar() : elegir();
    const otra = !E.lista && !E.practica && E.hayAbierta ? h('div', {}, copias(), boton('Cerrar esta partida', cerrar)) : null;
    caja.replaceChildren(
      h('header', {}, h('h2', {id: 'mp-t'}, E.practica ? 'Práctica' : 'Mi PS5'), h('button', {clase: 'mp-x', type: 'button', disabled: !!ocupado, 'aria-label': 'Cerrar', onclick: () => dlg.close()}, '✕')),
      h('div', {role: 'status', 'aria-live': 'polite'}, ocupado && h('p', {clase: 'mp-va'}, ocupado),
        aviso && h('p', {clase: aviso.mal ? 'mp-aviso mp-mal' : 'mp-aviso'}, aviso.texto, aviso.detalle && h('small', {}, aviso.detalle))),
      ...[!E.hayAbierta && window.TallerGuia?.nodo(), !E.hayAbierta && window.TallerBuscar?.nodo(), cuerpo, otra, !E.hayAbierta && delTelefono(), respaldos(), enviarLaptop(), E.hayAbierta && window.TallerGuia?.nodo(),
        window.SaveGarageAndroid?.menu && boton('Volver al menú principal', () => { if (!sinGuardar() || confirm('Tienes cambios sin guardar. ¿Salir de todos modos?')) window.SaveGarageAndroid.menu(); })].filter(Boolean),
      ...(E.lista && !cambiar && !E.practica ? [h('p', {clase: 'mp-pie'}, 'PS5 en ' + E.host + ' ', h('button', {type: 'button', clase: 'mp-liga', disabled: !!ocupado, onclick: () => { cambiar = true; revision = null; pinta(); }}, 'Cambiar o revisar'))] : []));
  }
  async function mostrar() {
    if (!dlg.open && !ocupado) aviso = null;
    try { E = await pide('/api/taller/estado'); } catch { return; }
    pinta();
    if (!dlg.open) dlg.showModal();
  }
  async function inicio() {
    document.body.append(dlg);
    try { E = await pide('/api/taller/estado'); } catch { return; }
    if (E.practica) { abre.textContent = 'Abrir otra, guardar copia o cerrar'; document.body.classList.add('en-practica'); }
    document.body.prepend(abre);
    if (!E.hayAbierta) mostrar();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', inicio); else inicio();
})();
