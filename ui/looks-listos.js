// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// Looks listos: ponen un atuendo en un espacio vacío y eligen peinado y barba, todo como cambios sin guardar del editor.
// Solo llevan prendas y formas de usarlas que el revisor de Save Garage acepta sin advertencias.
(() => {
  'use strict';
  const LOOKS = [{
    id: 'traje-negro', who: 'jason', nombre: 'Traje negro', de: 'Jason',
    trae: 'Saco, camisa satinada, pantalón y zapatos de cuero negros, con melena de raya en medio y barba sin recortar, en negro azabache.',
    prendas: [['7486532f', '44e21c90'], ['34cc5ba9', 'cb0c56d7'], ['f1c72ab8', '44e21c90'], ['46cefaec', '1e2f0834']],
    pelo: {style: '4fdcecf8', colour: '09002d44', beard: '6bfbdc1a', beardColour: '4c110104'},
  }, {
    id: 'noche-burdeos-jason', who: 'jason', nombre: 'Noche burdeos', de: 'Jason', pelos: 'El peinado sí cambia',
    trae: 'Saco estampado dorado y negro, camisa satinada burdeos, pantalón satinado y zapatos de charol negros, y reloj de oro, con el pelo corto hacia atrás en castaño oscuro. Combina con el de Lucia.',
    prendas: [['b718d853', '44e21c90'], ['3b48e5a6', 'cb0c56d7'], ['0e4ce3c3', '44e21c90'], ['aa3d323f', '1e2f0834'], ['e7847a6b', '44e21c90']],
    pelo: {style: 'ae893a57', colour: 'ca00e972'},
  }, {
    id: 'kiryu', who: 'jason', nombre: 'Kiryu', de: 'Jason', pelos: 'El peinado sí cambia',
    trae: 'Traje claro de saco y pantalón, camisa satinada burdeos y mocasines con herraje de piel de serpiente blanca y café, con el pelo en puntas hacia atrás en negro azabache. Combina con el de Kaoru.',
    prendas: [['dd87277f', '44e21c90'], ['3b48e5a6', 'cb0c56d7'], ['7e50cbdd', '44e21c90'], ['7d927213', '44e21c90']],
    pelo: {style: '3cf07332', colour: '09002d44'},
  }, {
    id: 'noche-burdeos', who: 'lucia', nombre: 'Noche burdeos', de: 'Lucia', pelos: 'El peinado sí cambia',
    trae: 'Minivestido burdeos de cuello halter, tacones negros de cuero, aros grandes y esclavas doradas, con un recogido pulido en castaño oscuro.',
    prendas: [['e9fc5726', '44e21c90'], ['fa01d66f', '44e21c90'], ['4f4a1246', '44e21c90'], ['6e374980', '44e21c90']],
    pelo: {style: 'bf6ff707', colour: 'afa8b4c2'},
  }, {
    id: 'kaoru', who: 'lucia', nombre: 'Kaoru', de: 'Lucia', pelos: 'El peinado sí cambia',
    trae: 'Blazer negro, blusa blanca satinada, pantalón de vestir ancho a rayas finas y tacones negros, con un recogido pulido en castaño oscuro. Combina con el de Kiryu.',
    prendas: [['d2f83dff', '44e21c90'], ['f92f9309', '05c36e72'], ['a86884d4', '0ca9532a'], ['fa01d66f', '44e21c90']],
    pelo: {style: 'bf6ff707', colour: 'afa8b4c2'},
  }, {
    id: 'traje-negro-lucia', who: 'lucia', nombre: 'Traje negro', de: 'Lucia', pelos: 'El peinado sí cambia',
    trae: 'Blazer negro, blusa satinada, pantalón de cuero acampanado y tacones, todo en negro, con melena lisa en negro azabache.',
    prendas: [['d2f83dff', '44e21c90'], ['249d1f28', '05c36e72'], ['31605944', '44e21c90'], ['fa01d66f', '44e21c90']],
    pelo: {style: 'e5b081a3', colour: '09002d44'},
  }];
  const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  let P = null, ocupado = false;
  // el espacio donde este look está puesto sin guardar, o null
  const puesto = (f, l) => Object.entries(P.borrador(f).outfitEditor?.[l.who]?.slots || {}).find(([, x]) => x && igual(x.kits, l.prendas))?.[0] || null;

  // el primer espacio vacío que no sea el que lleva puesto; avisa y da null si no hay
  function vacio(f, l, c) {
    const sl = c.slots.find(x => !x.unknown && x.slot !== c.current?.slot && P.libre(f, l.who, x));
    if (!sl) P.avisa(`${l.de} no tiene espacios de atuendo vacíos. Quita uno en Atuendos guardados y vuelve a intentarlo.`, 'bad');
    return sl;
  }
  // solo para verlo: se abre en el editor 3D y no queda en los cambios
  async function ver(f, l) {
    const datos = await P.lee(f), c = datos.characters?.find(x => x.key === l.who);
    if (!c || c.problem) return P.avisa('No pude leer los atuendos de esta partida.', 'bad');
    const sl = vacio(f, l, c);
    if (!sl) return;
    await P.ver(f, l.who, sl.slot, l, datos.generic);
    P.avisa('Solo lo estás viendo. Para agregarlo, vuelve y toca Usar este look.');
  }
  async function pon(f, l) {
    const datos = await P.lee(f), c = datos.characters?.find(x => x.key === l.who);
    if (!c || c.problem) return P.avisa('No pude leer los atuendos de esta partida. No se cambió nada.', 'bad');
    if (puesto(f, l)) return;
    const sl = vacio(f, l, c);
    if (!sl) return;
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
    const ya = P.guardado();
    return LOOKS.map(l => { const slot = puesto(f, l);
      return `<section class="tl" data-no-i18n aria-labelledby="tl-${l.id}"><h3 id="tl-${l.id}">Look listo para ${l.de}: ${l.nombre}</h3><p>${l.trae}</p>
        ${slot ? `<p class="tl-si" role="status">✓ ${ya ? 'Guardado en esta partida.' : 'Agregado a tus cambios. Falta guardarlos en la partida.'}</p>
          <div class="tl-b"><button type="button" class="mp-b mp-1" data-tl="abre" data-tl-id="${l.id}">Modificar en 3D</button><button type="button" class="mp-b" data-tl="quita" data-tl-id="${l.id}">Quitar</button></div>`
        : `<p>Usa un espacio vacío, así que no reemplaza ningún atuendo. ${l.pelos || 'El peinado y la barba sí cambian'} en todos los atuendos de ${l.de}.</p>
          <div class="tl-b"><button type="button" class="mp-b mp-1" data-tl="pon" data-tl-id="${l.id}">Usar este look</button><button type="button" class="mp-b" data-tl="ver" data-tl-id="${l.id}">Ver en 3D</button></div>`}</section>`; }).join('');
  }
  document.addEventListener('click', async e => {
    const b = e.target.closest?.('[data-tl]'), f = P?.archivo(), l = b && LOOKS.find(x => x.id === b.dataset.tlId);
    if (!l || !f || ocupado) return;
    ocupado = true;
    try {
      if (b.dataset.tl === 'abre') { const slot = puesto(f, l); if (slot) await P.abre(f, l.who, slot); return; }
      if (b.dataset.tl === 'ver') return await ver(f, l);
      if (b.dataset.tl === 'pon') await pon(f, l); else quita(f, l);
      P.dibuja();
    } catch { P.avisa('No se pudo cambiar el look.', 'bad'); } finally { ocupado = false; }
  });
  window.TallerLooks = {conecta: p => { P = p; }, tarjetas, LOOKS};
})();
