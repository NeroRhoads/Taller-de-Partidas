// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// Peinados, barbas, cejas y pestañas del editor 3D: el juego no los guarda como ropa, así que se eligen en Barbería.
(() => {
  'use strict';
  const PIEZAS = ['style', 'beard', 'brows', 'lashes'];
  // lo que ofrece Barbería para ese modelo: {tipo, id, nombre} o null
  function busca(R, who, id) {
    for (const tipo of PIEZAS) {
      const x = (R?.offer?.[who]?.[tipo] || []).find(o => o.id === id);
      if (x) return {tipo, id, nombre: x.name};
    }
    return null;
  }
  // deja elegido en Barbería lo que se lleva puesto en el editor; quita lo que el editor abrió puesto y ya no está
  function pon(d, R, who, ids, abiertas, elige) {
    const actual = R?.characters?.find(c => c.key === who)?.current || {}, van = ids.map(id => busca(R, who, id)).filter(Boolean);
    const b = d.barber?.[who];
    for (const tipo of PIEZAS) {
      if (b?.[tipo] && abiertas.includes(b[tipo]) && !van.some(v => v.tipo === tipo)) delete b[tipo];
    }
    for (const v of van) if (actual[v.tipo]?.id !== v.id || d.barber?.[who]?.[v.tipo]) elige(v.tipo, v.id);
    if (d.barber?.[who] && !Object.keys(d.barber[who]).length) delete d.barber[who];
    if (d.barber && !Object.keys(d.barber).length) delete d.barber;
  }
  const elegidas = (d, who) => PIEZAS.map(t => d?.barber?.[who]?.[t]).filter(Boolean);
  // los colores elegidos en Barbería, [raíz, puntas] en #rrggbb, para pintar el 3D; null: el color propio del peinado
  function tono(d, R, who) {
    const de = id => { const s = id && R?.swatches?.[id]; return s?.[0] ? [s[0], s[1] || s[0]] : null; };
    return {pelo: de(d?.barber?.[who]?.colour), barba: de(d?.barber?.[who]?.beardColour)};
  }
  window.TallerPelo = {busca, pon, elegidas, tono};
})();
