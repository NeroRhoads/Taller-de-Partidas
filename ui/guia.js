// Taller de Partidas (versión modificada de Save Garage, no la oficial).
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
// La guía ilustrada, dentro de la app y sin internet. Su contenido está en guia/index.html (la misma página de la nube);
// herramientas/adaptar.py la pone aquí. Vive en un shadow DOM para que sus estilos no toquen los de la app.
(() => {
  'use strict';
  const ESTILO = /*GUIA_ESTILO*/'';
  const CUERPO = /*GUIA_CUERPO*/'';
  const arranca = document => {/*GUIA_CODIGO*/};
  const dlg = document.createElement('dialog');
  dlg.className = 'guia'; dlg.dataset.noI18n = ''; dlg.setAttribute('aria-label', 'Guía');
  dlg.innerHTML = '<button type="button" class="mp-x" data-guia-cierra aria-label="Cerrar la guía">✕</button><div></div>';
  let raiz = null;
  function abre() {
    if (!raiz) {
      raiz = dlg.lastElementChild.attachShadow({mode: 'open'});
      raiz.innerHTML = `<style>${ESTILO} h1, h2 { font-weight: 800; }</style><div class="cuerpo">${CUERPO}</div>`;
      arranca(raiz);
      raiz.addEventListener('click', e => {      // las ligas de la portada: dentro del shadow DOM no saltan solas
        const a = e.target.closest?.('a[href^="#"]'); if (!a) return;
        e.preventDefault(); raiz.getElementById(a.getAttribute('href').slice(1))?.scrollIntoView();
      });
    }
    if (!dlg.isConnected) document.body.append(dlg);
    dlg.showModal(); dlg.scrollTop = 0;
  }
  const boton = () => '<button type="button" class="mp-b guia-abre" data-guia-abre data-no-i18n>Guía: cómo usar la app</button>';
  document.addEventListener('click', e => {
    if (e.target.closest?.('[data-guia-abre]')) abre();
    else if (e.target.closest?.('[data-guia-cierra]')) dlg.close();
  });
  window.TallerGuia = {boton, nodo: () => { const d = document.createElement('div'); d.innerHTML = boton(); return d.firstElementChild; }};
})();
