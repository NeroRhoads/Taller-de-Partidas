// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// TEMPORAL: lista de prendas y peinados por confirmar dentro del juego. No lee ni cambia la partida; las casillas y
// los comentarios se guardan en este teléfono, y solo van a la laptop del usuario cuando toca el botón. Solo sale sin partida abierta. Para quitarla: este
// archivo y sus líneas en herramientas/adaptar.py, mi-ps5.js y taller.css.
(() => {
  'use strict';
  const FT = 'Ferruccio Tucci, en Ocean Beach. Hay más sucursales en Decor District, Capri y Waning Sands.';
  const BB = 'Barnacle Beauties, al sur de Key Lento, junto a la joyería The Siren’s Chest.';
  const COSAS = [
    {id: 'pantalon', t: 'Relaxed Pressed Crease Pants', es: 'Sin nombre en español en la versión 1.0.2.1', c: 'Negro (Black)', d: FT,
      f: 'Manda foto del nombre. Si no aparece, anota cómo se llama el pantalón de vestir negro.'},
    {id: 'saco', t: 'Single Breasted Blazer', es: 'Blazer de botonadura sencilla', c: 'Negro (Black)', d: FT, f: 'Que sea el negro liso, no el satinado ni el de rayas.'},
    {id: 'zapatos', t: 'Wingtip Brogues', es: 'Brogues con punta o Brogues con puntera', c: 'Cuero negro (Black Leather)',
      d: `Prueba en Callus: Ocean Beach, Decor District, Capri o Waning Sands. También en ${FT}`,
      f: 'En internet solo confirman los de charol (Black Patent Leather). Si no hay de cuero, compra esos y anótalo.'},
    {id: 'peinado', t: 'Wavy Center Part', es: 'Ondulado con la raya al medio o Raya en medio ondulado', c: 'Negro azabache (Jet Black)', d: BB, p: 'Unos $60', f: 'Es exclusivo de esta peluquería.'},
    {id: 'barba', t: 'Untrimmed Growth', es: 'Crecimiento sin recortar o Pelo crecido sin recortar', c: 'Negro azabache intenso (Intense Jet Black)', d: BB, p: 'Unos $27',
      f: 'La app todavía no puede escribir esta barba: es la que más ayuda.'},
  ];
  const PASOS = [
    {id: 'puesto', t: 'Ponle todo a Jason'}, {id: 'atuendo', t: 'Guárdalo como atuendo en su clóset'}, {id: 'guardado', t: 'Haz un guardado manual'},
    {id: 'bajada', t: 'Cierra GTA VI, baja esa partida con la app y ábrela'}, {id: 'laptop', t: 'Manda la copia a la laptop y avisa a Claude'}];
  const KEY = 'taller-por-confirmar', TODO = [...COSAS, ...PASOS];
  let hecho;
  try { hecho = new Set(JSON.parse(localStorage.getItem(KEY) || '[]')); } catch { hecho = new Set(); }
  const NOTAS = 'taller-por-confirmar-notas', GENERAL = {id: 'general', t: 'Otro comentario'};
  let notas, mandando = false;
  try { notas = JSON.parse(localStorage.getItem(NOTAS) || '{}') || {}; } catch { notas = {}; }
  const cuenta = () => TODO.filter(x => hecho.has(x.id)).length;
  const casilla = x => `<label class="mp-check"><input type="checkbox" data-pc="${x.id}" ${hecho.has(x.id) ? 'checked' : ''}><strong>${x.t}</strong></label>`;
  const nota = x => `<label class="pc-nota">${x === GENERAL ? 'Cualquier otra cosa que quieras decirle a Claude' : 'Tu comentario'}<textarea data-pc-nota="${x.id}" rows="2" maxlength="3000" ${x === GENERAL ? '' : `aria-label="Tu comentario sobre ${x.t}"`}></textarea></label>`;
  const texto = () => [...TODO, GENERAL].filter(x => hecho.has(x.id) || notas[x.id]?.trim())
    .map(x => `[${x === GENERAL ? '-' : hecho.has(x.id) ? 'x' : ' '}] ${x.t}\n${(notas[x.id] || '').trim()}`.trim()).join('\n\n');
  // pendiente: hay algo escrito o marcado que la laptop aún no tiene. Solo avisa; mandar siempre lo decide el usuario
  const ENVIADO = 'taller-por-confirmar-enviado';
  let enviado = '', laptop = false, buscando = false;
  try { enviado = localStorage.getItem(ENVIADO) || ''; } catch { /* sin memoria: se avisa de más, no de menos */ }
  const pendiente = () => !!texto() && texto() !== enviado;
  const aviso = () => !pendiente() ? '' : laptop ? 'Tu laptop está conectada: ya puedes mandar tus comentarios' : 'Comentarios guardados, listos para enviar cuando conectes la laptop';
  function refresca() {
    for (const n of document.querySelectorAll('[data-pc-n]')) n.textContent = `${cuenta()} de ${TODO.length}`;
    for (const n of document.querySelectorAll('[data-pc-aviso]')) { n.textContent = aviso(); n.hidden = !aviso(); }
  }
  async function busca() {
    if (buscando || document.hidden || !pendiente()) return;
    buscando = true;
    try { laptop = !!(await (await fetch('/api/taller/notas-laptop', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'})).json()).conectada; } catch { laptop = false; }
    buscando = false; refresca();
  }
  const dlg = document.createElement('dialog');
  dlg.className = 'mp'; dlg.dataset.noI18n = ''; dlg.setAttribute('aria-labelledby', 'pc-t');
  dlg.innerHTML = `<div class="mp-caja"><header><h2 id="pc-t">Buscar en el juego</h2><button type="button" class="mp-x" data-pc-cierra aria-label="Cerrar">✕</button></header>
    <p>Todo es para <strong>Jason</strong>. Marca lo que ya tengas y comenta si algo no sale como dice aquí. Se guarda en este teléfono y solo se manda a tu laptop cuando tocas el botón de abajo.</p>
    <p class="mp-aviso">Hazlo antes de usar el look listo de la app, para que la partida traiga solo lo que escribe el juego.</p>
    <section><h3>Qué comprar</h3><ul class="mp-lista">${COSAS.map(x => `<li class="pc">${casilla(x)}
      <p><b>En español:</b> ${x.es}</p><p><b>Color:</b> ${x.c}</p><p><b>Dónde:</b> ${x.d}</p>${x.p ? `<p><b>Precio:</b> ${x.p}</p>` : ''}<p>${x.f}</p>${nota(x)}</li>`).join('')}</ul></section>
    <section><h3>Después</h3><ul class="mp-lista">${PASOS.map(x => `<li>${casilla(x)}</li>`).join('')}</ul>${nota(GENERAL)}</section>
    <p class="pc-falta" data-pc-aviso hidden></p><button type="button" class="mp-b mp-1" data-pc-manda>Mandar a mi laptop</button><p class="mp-aviso" role="status" data-pc-estado hidden></p>
    <p class="mp-pie">Los lugares y precios vienen de guías de internet y no todas coinciden. Si algo no está ahí, anota dónde lo encontraste.</p>
    <button type="button" class="mp-b" data-pc-cierra>Cerrar</button></div>`;
  document.body.append(dlg);
  for (const a of dlg.querySelectorAll('[data-pc-nota]')) a.value = notas[a.dataset.pcNota] || '';
  const di = (t, mal) => { const p = dlg.querySelector('[data-pc-estado]'); p.hidden = !t; p.textContent = t; p.classList.toggle('mp-mal', !!mal); };
  async function manda() {
    if (mandando) return;
    const t = texto();
    if (!t) return di('Marca algo o escribe un comentario primero.', true);
    mandando = true; di('Mandando…');
    try {
      const r = await fetch('/api/taller/notas', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({texto: t})});
      const j = await r.json().catch(() => ({}));
      if (!r.ok) di((j.mensaje || 'No se pudieron mandar.') + ' Tus comentarios siguen en este teléfono.', true);
      else { enviado = t; try { localStorage.setItem(ENVIADO, t); } catch { /* se avisará otra vez */ } di('Listo: tu laptop ya tiene tus comentarios.'); }
    } catch { di('No se pudieron mandar. Siguen guardados en este teléfono.', true); }
    mandando = false; refresca();
  }
  const boton = () => `<button type="button" class="mp-b pc-abre" data-pc-abre data-no-i18n>Buscar en el juego · <span data-pc-n>${cuenta()} de ${TODO.length}</span><small class="pc-falta" data-pc-aviso ${aviso() ? '' : 'hidden'}>${aviso()}</small></button>`;
  document.addEventListener('click', e => {
    if (e.target.closest?.('[data-pc-abre]')) { dlg.showModal(); dlg.scrollTop = 0; di(''); refresca(); busca(); }
    else if (e.target.closest?.('[data-pc-manda]')) manda();
    else if (e.target === dlg || e.target.closest?.('[data-pc-cierra]')) dlg.close();
  });
  dlg.addEventListener('input', e => {
    const id = e.target.dataset?.pcNota; if (!id) return;
    notas[id] = e.target.value; di(''); refresca();
    try { localStorage.setItem(NOTAS, JSON.stringify(notas)); } catch { di('No se pudo guardar en el teléfono. Mándalo antes de cerrar la app.', true); }
  });
  dlg.addEventListener('change', e => {
    const id = e.target.dataset?.pc; if (!id) return;
    e.target.checked ? hecho.add(id) : hecho.delete(id);
    try { localStorage.setItem(KEY, JSON.stringify([...hecho])); } catch { /* sin espacio: queda hasta cerrar la app */ }
    di(''); refresca();
  });
  setInterval(busca, 30000); busca();
  const nodo = () => { const d = document.createElement('div'); d.innerHTML = boton(); return d.firstElementChild; };
  window.TallerBuscar = {boton, nodo};
})();
