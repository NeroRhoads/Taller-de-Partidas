// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// TEMPORAL: lista de prendas y peinados por confirmar dentro del juego. No lee ni cambia la partida; las casillas y
// los comentarios se guardan en este teléfono, y solo van a la laptop del usuario cuando toca el botón. Solo sale sin partida abierta. Para quitarla: este
// archivo y sus líneas en herramientas/adaptar.py, mi-ps5.js y taller.css.
(() => {
  'use strict';
  // los looks que el usuario arma en el juego y guarda en el clóset, para compararlos con looks-listos.js. Kaoru lleva ahí otros
  // tacones mientras no se sepa cómo guarda el juego los de punta (e89c5f5f)
  const TRAJES = [
    {id: 'a-jason', q: 'Jason', n: 'Traje negro de Jason', t: 'Guardé el Traje negro de Jason', piezas: [
      ['jason/7486532f', 'Saco', 'Single Breasted Blazer', 'Black'],
      ['jason/34cc5ba9', 'Camisa', 'Slim Fit Long Sleeve Shirt', 'Black Satin'],
      ['jason/f1c72ab8', 'Pantalón', 'Relaxed Pressed Crease Pants', 'Black'],
      ['jason/46cefaec', 'Zapatos', 'Wingtip Brogues', 'Black Leather'],
      ['hair/jason/4fdcecf8', 'Peinado', 'Wavy Center Part', 'Jet Black'],
      ['hair/jason/6bfbdc1a', 'Barba', 'Untrimmed Growth', 'Intense Jet Black']],
      f: 'Los zapatos son los de cuero, no los de charol ni los mocasines.'},
    {id: 'a-lucia', q: 'Lucia', n: 'Traje negro de Lucia', t: 'Guardé el Traje negro de Lucia', piezas: [
      ['lucia/d2f83dff', 'Saco', 'Single Breasted Blazer', 'Black'],
      ['lucia/249d1f28', 'Blusa', 'Long Sleeve Satin Blouse', 'Black'],
      ['lucia/31605944', 'Pantalón', 'Split Flared Leggings', 'Black Leather'],
      ['lucia/fa01d66f', 'Tacones', 'Ankle Strap Stilettos', 'Black Leather'],
      ['hair/lucia/e5b081a3', 'Peinado', 'Straight Classic', 'Jet Black', 'Cualquier peluquería, $69']],
      f: 'El peinado está en la pestaña Standard.'},
    {id: 'a-kiryu', q: 'Jason', n: 'Kiryu, para Jason', t: 'Guardé el look de Kiryu', piezas: [
      ['jason/dd87277f', 'Saco', 'Single Breasted Blazer', 'Taupe', 'Nola, $569'],
      ['jason/3b48e5a6', 'Camisa', 'Slim Fit Long Sleeve Shirt', 'Burgundy Satin', 'Nola, $279'],
      ['jason/7e50cbdd', 'Pantalón', 'Relaxed Pressed Crease Pants', 'Taupe', 'Nola, $619'],
      ['jason/7d927213', 'Zapatos', 'Horsebit Loafers', 'Brown & White Snakeskin'],
      ['hair/jason/3cf07332', 'Peinado', 'Backswept Spiky', 'Jet Black', 'A Better You, en Belville, $45']],
      f: 'Los mocasines ya los tienes. La ropa que falta está toda en Nola: Ocean Beach, Capri, Decor District y Peacock Bay. La barba no cambia.'},
    {id: 'a-kaoru', q: 'Lucia', n: 'Kaoru, para Lucia', t: 'Guardé el look de Kaoru', piezas: [
      ['lucia/d2f83dff', 'Saco', 'Single Breasted Blazer', 'Black'],
      ['lucia/f92f9309', 'Blusa', 'Long Sleeve Satin Blouse', 'White'],
      ['lucia/a86884d4', 'Pantalón', 'Wide Leg Dress Pants', 'Black Pinstripe'],
      ['lucia/e89c5f5f', 'Zapatos', 'Pointed Toe Court Shoes', 'Black Patent Leather'],
      ['hair/lucia/bf6ff707', 'Peinado', 'Sleek Bun', 'Intense Dark Brown', 'Cualquier peluquería, $77']],
      f: 'Ya tienes toda la ropa. El peinado hay que pagarlo otra vez, porque el juego solo guarda el que lleva puesto. Los zapatos son los de charol, no los de encaje.'},
    {id: 'a-burdeos-jason', q: 'Jason', n: 'Noche burdeos de Jason', t: 'Guardé Noche burdeos de Jason', joyas: true, piezas: [
      ['jason/b718d853', 'Saco', 'Single Breasted Blazer', 'Black & Gold Jacquard', 'Ferruccio Tucci, $1,400'],
      ['jason/3b48e5a6', 'Camisa', 'Slim Fit Long Sleeve Shirt', 'Burgundy Satin', 'Nola, $279. Es la misma de Kiryu'],
      ['jason/0e4ce3c3', 'Pantalón', 'Relaxed Pressed Crease Pants', 'Black Satin', 'Te lo da la misión Ocean Beach'],
      ['jason/aa3d323f', 'Zapatos', 'Leather Oxfords', 'Black Patent', 'Te los da la misión Lawyer Up'],
      ['jason/e7847a6b', 'Reloj', 'Triple Chronograph Watch', 'Gold Chainlink', 'Nola, $1,889'],
      ['hair/jason/ae893a57', 'Peinado', 'Short Slick Back', 'Dark Brown', 'A Better You, AU Courant o Hair By Clair, $105']],
      f: 'Déjalo para el final: el pantalón y los zapatos no se compran, llegan con la historia. La barba no cambia.'},
    {id: 'a-burdeos-lucia', q: 'Lucia', n: 'Noche burdeos de Lucia', t: 'Guardé Noche burdeos de Lucia', joyas: true, piezas: [
      ['lucia/e9fc5726', 'Vestido', 'Peep Hole Halter Mini Dress', 'Burgundy', 'This / That, en Ocean Beach o Decor District, $315'],
      ['lucia/fa01d66f', 'Tacones', 'Ankle Strap Stilettos', 'Black Leather'],
      ['lucia/4f4a1246', 'Aros', 'Large Hoop Earrings', 'Gold'],
      ['lucia/6e374980', 'Esclavas', 'Triple Bangle Set', 'Gold', 'Bargain World, $15'],
      ['hair/lucia/bf6ff707', 'Peinado', 'Sleek Bun', 'Intense Dark Brown', 'Cualquier peluquería, $77']],
      f: 'Los tacones y los aros ya los tienes. Lleva el mismo peinado que Kaoru: haz los dos seguidos y lo pagas una vez.'},
  ];
  // peinados cuyo broche no se puede colocar en el visor 3D: hacen falta capturas del juego (los ejemplos vienen en el zip de modelos)
  const BROCHES = [
    {id: 'b-pinned', foto: 'dd5b5249', t: 'High Pinned Bun & Wavy Framing', d: 'Onyx Salon, en Decor District.', p: '$85'},
    {id: 'b-negro', foto: 'df486839', t: 'Wavy Side Part & Black Pin', d: 'Salon Pérez, en Little Cuba.', p: '$76'},
    {id: 'b-dorado', foto: 'd5dc5561', t: 'Wavy Side Part & Gold Pin', d: 'Oomph!, en Washington Beach.', p: '$95'},
    {id: 'b-mymy', foto: '254bc70b', t: 'High Bun & MyMy Clip', d: 'Se desbloquea escaneando con WAiNK una revista en una mansión de Coconut Cove Court, al oeste de Capri: piso de arriba, junto a la ventana. Después se compra en la peluquería.', p: '$78'},
    {id: 'b-flor', foto: '27cb6724', t: 'Floral Bun & Wavy Framing', d: 'Se desbloquea escaneando con WAiNK una revista en Studio In House, al sur de Decor District: taller junto al mural del caballo, en el piso, detrás de una moto. Después se compra en la peluquería.', p: '$95'},
    {id: 'b-clip', foto: 'e69792b9', t: 'Straight Side Ponytail & Clip', d: 'AU Courant, en Peacock Bay.', p: '$77'},
  ].map(x => ({...x, q: 'Foto de Lucia'}));
  const PASOS = [
    {id: 'v17-guardado', t: 'Haz un guardado manual con los atuendos ya en el clóset'},
    {id: 'v17-bajada', t: 'Cierra GTA VI, baja esa partida con la app y ábrela'}, {id: 'v17-laptop', t: 'Manda la copia a la laptop y avisa a Claude'}];
  const KEY = 'taller-por-confirmar', TODO = [...TRAJES, ...BROCHES, ...PASOS];
  let hecho;
  try { hecho = new Set(JSON.parse(localStorage.getItem(KEY) || '[]')); } catch { hecho = new Set(); }
  const NOTAS = 'taller-por-confirmar-notas', GENERAL = {id: 'v17-general', t: 'Otro comentario'};
  let notas, mandando = false;
  try { notas = JSON.parse(localStorage.getItem(NOTAS) || '{}') || {}; } catch { notas = {}; }
  const cuenta = () => TODO.filter(x => hecho.has(x.id)).length;
  const casilla = x => `<label class="mp-check"><input type="checkbox" data-pc="${x.id}" ${hecho.has(x.id) ? 'checked' : ''}><strong>${x.t}</strong></label>`;
  const nota = x => `<label class="pc-nota">${x === GENERAL ? 'Cualquier otra cosa que quieras decirle a Claude' : 'Tu comentario'}<textarea data-pc-nota="${x.id}" rows="2" maxlength="3000" ${x === GENERAL ? '' : `aria-label="Tu comentario sobre ${x.t}"`}></textarea></label>`;
  const texto = () => [...TODO, GENERAL].filter(x => hecho.has(x.id) || notas[x.id]?.trim())
    .map(x => `[${x === GENERAL ? '-' : hecho.has(x.id) ? 'x' : ' '}] ${x.q ? `${x.q}: ` : ''}${x.t}\n${(notas[x.id] || '').trim()}`.trim()).join('\n\n');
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
    <p>Lo que queda por hacer dentro del juego. Marca lo que termines y comenta si algo no sale como dice aquí. Se guarda en este teléfono y solo se manda a tu laptop cuando tocas el botón de abajo.</p>
    <p class="mp-aviso">Todavía no uses los looks listos de la app: primero guarda estos atuendos en el juego y espera a que Claude te confirme.</p>
    ${TRAJES.map(x => `<section><h3>${x.n}</h3><p>Ponle todo esto y guárdalo como atuendo en su clóset.</p><div class="pc">
      <ul class="pc-piezas">${x.piezas.map(([foto, que, t, color, donde]) => `<li><img data-pc-foto="${foto}" alt="" hidden><span><b>${que}</b><strong>${t}</strong><span>${color}</span>${donde ? `<span>${donde}</span>` : ''}</span></li>`).join('')}</ul>
      <p>${x.f}</p><p>Las fotos del pelo muestran la forma, no el color.</p>${x.joyas ? '' : '<p>El look va sin joyas. Si te gustan, déjaselas y coméntalo.</p>'}${casilla(x)}${nota(x)}</div></section>`).join('')}
    <section><h3>Fotos de peinados de Lucia</h3>
      <p>A estos ${BROCHES.length} les falta el broche en el visor 3D. Con capturas del juego Claude puede ver dónde va. Son opcionales: con uno ya ayudas.</p>
      <ul class="pc-como"><li>Toma 4 capturas como las del ejemplo: de frente, de cada lado y por atrás.</li><li>Acerca la cámara hasta que la cabeza llene casi toda la imagen, con buena luz, sin sombrero y sin HDR.</li><li>Toma una más, bien de cerca, del broche. En el ejemplo no sale porque es justo lo que falta.</li><li>Pásale las capturas a Claude en el chat. El botón de abajo solo manda texto.</li></ul>
      <ul class="mp-lista">${BROCHES.map(x => `<li class="pc">${casilla(x)}<img class="pc-guia" data-pc-foto="${x.ruta || `guia/${x.foto}`}" alt="${x.ruta ? `Así se ve en el visor 3D: ${x.t}` : 'Ejemplo de las cuatro tomas: de frente, lado izquierdo, lado derecho y por atrás'}" hidden>
      <p><b>Dónde:</b> ${x.d}</p>${x.p ? `<p><b>Precio:</b> ${x.p}</p>` : ''}${x.f ? `<p>${x.f}</p>` : ''}${nota(x)}</li>`).join('')}</ul></section>
    <section><h3>Después</h3><ul class="mp-lista">${PASOS.map(x => `<li>${casilla(x)}</li>`).join('')}</ul>${nota(GENERAL)}</section>
    <p class="pc-falta" data-pc-aviso hidden></p><button type="button" class="mp-b mp-1" data-pc-manda>Mandar a mi laptop</button><p class="mp-aviso" role="status" data-pc-estado hidden></p>
    <p class="mp-pie">Los lugares y precios vienen de GTA Fits, GTA6Guides, How To Video Game, AllThings.How y Dexerto, y no todos coinciden. Si algo no está ahí, anota dónde lo encontraste.</p>
    <button type="button" class="mp-b" data-pc-cierra>Cerrar</button></div>`;
  document.body.append(dlg);
  for (const a of dlg.querySelectorAll('[data-pc-nota]')) a.value = notas[a.dataset.pcNota] || '';
  // las fotos salen de los modelos 3D que el usuario importó en este teléfono; sin ellos, la lista va sin fotos
  let fotos = false;
  async function pideFotos() {
    if (fotos) return;
    try {
      const base = (await (await fetch('/api/models3d')).json()).assets?.base;
      if (!base) return;
      fotos = true;
      for (const i of dlg.querySelectorAll('[data-pc-foto]')) { i.onload = () => { i.hidden = false; }; i.src = new URL(`thumbs/${i.dataset.pcFoto}.webp`, base).href; }
    } catch { /* sin fotos */ }
  }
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
    if (e.target.closest?.('[data-pc-abre]')) { dlg.showModal(); dlg.scrollTop = 0; di(''); refresca(); busca(); pideFotos(); }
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
