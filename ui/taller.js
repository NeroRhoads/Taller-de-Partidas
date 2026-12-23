// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// Muestra el nombre de esta app donde la página habla de sí misma. Los avisos legales, los créditos y los textos sobre
// apoyar al autor o sobre la versión oficial conservan el nombre original, como pide el NOTICE.
(() => {
  'use strict';
  const VIEJO = /Save Garage(?! Pairing)/g, NUEVO = 'Taller de Partidas';
  const LEGAL = /NotHGM|Based on|©|savegarage\.dev|official|oficial|support|apoy|VIP|Discord|GitHub/i;
  const SALTA = 'script,style,textarea,.legal,.credit,[data-taller-legal]';
  const ATTRS = ['title', 'aria-label', 'placeholder', 'alt'];
  // "Save Garage Pairing" es como sale en la lista de la PS5: no se cambia
  const cambia = t => (t && t.includes('Save Garage') && !LEGAL.test(t) ? t.replace(VIEJO, NUEVO) : t);
  function texto(n) {
    if (!n.data.includes('Save Garage') || n.parentElement?.closest(SALTA)) return;
    const t = cambia(n.data); if (t !== n.data) n.data = t;
  }
  function elemento(e) {
    for (const a of ATTRS) { const v = e.getAttribute(a); if (v && v.includes('Save Garage')) { const t = cambia(v); if (t !== v) e.setAttribute(a, t); } }
  }
  function todo(r) {
    if (r.nodeType === 3) { texto(r); return; }
    if (r.nodeType !== 1) return;
    elemento(r);
    const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    while (w.nextNode()) (w.currentNode.nodeType === 3 ? texto : elemento)(w.currentNode);
  }
  new MutationObserver(l => { for (const m of l) {
    if (m.type === 'characterData') texto(m.target);
    else if (m.type === 'attributes') elemento(m.target);
    else for (const n of m.addedNodes) todo(n);
  } }).observe(document.documentElement, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS});
  todo(document.documentElement);
  // el modo de práctica se anuncia arriba, para no confundirlo con una partida de verdad
  fetch('taller-modo.json', {cache: 'no-store'}).then(r => (r.ok ? r.json() : null)).then(m => {
    if (!m?.practica) return;
    const p = document.createElement('p');
    p.className = 'taller-practica'; p.dataset.noI18n = '';
    p.textContent = m.propia ? 'Modo de práctica · copia de tu partida, sin PS5' : 'Modo de práctica · partida inventada, sin PS5';
    document.body.prepend(p);
  }).catch(() => {});
})();
