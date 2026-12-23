// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// TEMPORAL: lista de prendas y peinados por confirmar dentro del juego. No lee ni cambia la partida y no usa la red; las
// casillas se guardan en este teléfono. Solo sale sin partida abierta. Para quitarla: este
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
  const cuenta = () => TODO.filter(x => hecho.has(x.id)).length;
  const casilla = x => `<label class="mp-check"><input type="checkbox" data-pc="${x.id}" ${hecho.has(x.id) ? 'checked' : ''}><strong>${x.t}</strong></label>`;
  const dlg = document.createElement('dialog');
  dlg.className = 'mp'; dlg.dataset.noI18n = ''; dlg.setAttribute('aria-labelledby', 'pc-t');
  dlg.innerHTML = `<div class="mp-caja"><header><h2 id="pc-t">Buscar en el juego</h2><button type="button" class="mp-x" data-pc-cierra aria-label="Cerrar">✕</button></header>
    <p>Todo es para <strong>Jason</strong>. Marca lo que ya tengas; se queda guardado en este teléfono.</p>
    <p class="mp-aviso">Hazlo antes de usar el look listo de la app, para que la partida traiga solo lo que escribe el juego.</p>
    <section><h3>Qué comprar</h3><ul class="mp-lista">${COSAS.map(x => `<li class="pc">${casilla(x)}
      <p><b>En español:</b> ${x.es}</p><p><b>Color:</b> ${x.c}</p><p><b>Dónde:</b> ${x.d}</p>${x.p ? `<p><b>Precio:</b> ${x.p}</p>` : ''}<p>${x.f}</p></li>`).join('')}</ul></section>
    <section><h3>Después</h3><ul class="mp-lista">${PASOS.map(x => `<li>${casilla(x)}</li>`).join('')}</ul></section>
    <p class="mp-pie">Los lugares y precios vienen de guías de internet y no todas coinciden. Si algo no está ahí, anota dónde lo encontraste.</p>
    <button type="button" class="mp-b" data-pc-cierra>Cerrar</button></div>`;
  document.body.append(dlg);
  const boton = () => `<button type="button" class="mp-b pc-abre" data-pc-abre data-no-i18n>Buscar en el juego · <span data-pc-n>${cuenta()} de ${TODO.length}</span></button>`;
  document.addEventListener('click', e => {
    if (e.target.closest?.('[data-pc-abre]')) { dlg.showModal(); dlg.scrollTop = 0; }
    else if (e.target === dlg || e.target.closest?.('[data-pc-cierra]')) dlg.close();
  });
  dlg.addEventListener('change', e => {
    const id = e.target.dataset?.pc; if (!id) return;
    e.target.checked ? hecho.add(id) : hecho.delete(id);
    try { localStorage.setItem(KEY, JSON.stringify([...hecho])); } catch { /* sin espacio: queda hasta cerrar la app */ }
    for (const n of document.querySelectorAll('[data-pc-n]')) n.textContent = `${cuenta()} de ${TODO.length}`;
  });
  const nodo = () => { const d = document.createElement('div'); d.innerHTML = boton(); return d.firstElementChild; };
  window.TallerBuscar = {boton, nodo};
})();
