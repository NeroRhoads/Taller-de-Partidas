// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// Looks listos: ponen un atuendo en un espacio vacío y eligen peinado y barba, todo como cambios sin guardar del editor.
// Solo llevan prendas y formas de usarlas que el revisor de Save Garage acepta sin advertencias.
(() => {
  'use strict';
  const LOOKS = [{
    id: 'traje-negro', who: 'jason', nombre: 'Traje negro', de: 'Jason',
    trae: 'Saco, camisa de satén, pantalón y zapatos negros, con melena de raya en medio y barba corta, en negro azabache.',
    prendas: [['9519b992', '44e21c90'], ['34cc5ba9', 'cb0c56d7'], ['efcfaed9', '44e21c90'], ['f2180bbe', '1e2f0834']],
    pelo: {style: '4fdcecf8', colour: '09002d44', beard: '61eede34', beardColour: '4c110104'},
  }];
  const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  let P = null, ocupado = false;
  // el espacio donde este look está puesto sin guardar, o null
  const puesto = (f, l) => Object.entries(P.borrador(f).outfitEditor?.[l.who]?.slots || {}).find(([, x]) => x && igual(x.kits, l.prendas))?.[0] || null;

  async function pon(f, l) {
    const datos = await P.lee(f), c = datos.characters?.find(x => x.key === l.who);
    if (!c || c.problem) return P.avisa('No pude leer los atuendos de esta partida. No se cambió nada.', 'bad');
    if (puesto(f, l)) return;
    const sl = c.slots.find(x => !x.unknown && x.slot !== c.current?.slot && P.libre(f, l.who, x));
    if (!sl) return P.avisa(`${l.de} no tiene espacios de atuendo vacíos. Quita uno en Atuendos guardados y vuelve a intentarlo.`, 'bad');
    P.ve(l.who);
    P.pon(f, l.who, sl.slot, {kits: l.prendas.map(k => [...k]), label: datos.generic, flag: 0});
    if (puesto(f, l) !== sl.slot) return;
    for (const [k, id] of Object.entries(l.pelo)) P.pelo(f, l.who, k, id);
    P.avisa('Look agregado a tus cambios. Falta guardarlos en la partida.');
  }
  function quita(f, l) {
    const d = P.borrador(f), slot = puesto(f, l), b = d.barber?.[l.who];
    if (slot) P.pon(f, l.who, slot, null);
    if (b) {
      for (const [k, id] of Object.entries(l.pelo)) if (b[k] === id) delete b[k];
      if (!Object.keys(b).length) delete d.barber[l.who];
      if (!P.cuentaPelo(d.barber)) delete d.barber;
    }
  }
  function tarjetas(f) {
    if (!P || !f) return '';
    return LOOKS.map(l => { const slot = puesto(f, l);
      return `<section class="tl" data-no-i18n aria-labelledby="tl-${l.id}"><h3 id="tl-${l.id}">Look listo para ${l.de}: ${l.nombre}</h3><p>${l.trae}</p>
        ${slot ? `<p class="tl-si" role="status">✓ Agregado a tus cambios. Falta guardarlos en la partida.</p>
          <div class="tl-b"><button type="button" class="mp-b mp-1" data-tl="abre" data-tl-id="${l.id}">Modificar en 3D</button><button type="button" class="mp-b" data-tl="quita" data-tl-id="${l.id}">Quitar</button></div>`
        : `<p>Usa un espacio vacío, así que no reemplaza ningún atuendo. El peinado y la barba sí cambian en todos los atuendos de ${l.de}.</p>
          <div class="tl-b"><button type="button" class="mp-b mp-1" data-tl="pon" data-tl-id="${l.id}">Usar este look</button></div>`}</section>`; }).join('');
  }
  document.addEventListener('click', async e => {
    const b = e.target.closest?.('[data-tl]'), f = P?.archivo(), l = b && LOOKS.find(x => x.id === b.dataset.tlId);
    if (!l || !f || ocupado) return;
    ocupado = true;
    try {
      if (b.dataset.tl === 'abre') { const slot = puesto(f, l); if (slot) await P.abre(f, l.who, slot); return; }
      if (b.dataset.tl === 'pon') await pon(f, l); else quita(f, l);
      P.dibuja();
    } catch { P.avisa('No se pudo cambiar el look.', 'bad'); } finally { ocupado = false; }
  });
  window.TallerLooks = {conecta: p => { P = p; }, tarjetas, LOOKS};
})();
