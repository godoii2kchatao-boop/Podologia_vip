/* PodoVip — interações da prévia. Dados em assets/js/config.js */
(function () {
  'use strict';
  var C = window.PODOVIP;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- Assunto da mensagem (geral | unha) ---------- */
  var subject = 'geral';

  function whatsappUrl(unit, subj) {
    var number = String(unit.whatsapp || C.marca.whatsappPadrao).replace(/\D/g, '');
    var msg = (C.mensagens[subj] || C.mensagens.geral).replace('{unidade}', unit.cidade);
    return 'https://wa.me/' + number + '?text=' + encodeURIComponent(msg);
  }
  function messageText(unit, subj) {
    return (C.mensagens[subj] || C.mensagens.geral).replace('{unidade}', unit.cidade);
  }
  function routeUrl(unit) {
    var dest = unit.endereco + ', ' + unit.cidadeUf + ', Brasil';
    return 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(dest);
  }

  function setSubject(subj) {
    subject = subj === 'unha' ? 'unha' : 'geral';
    $$('input[name="assunto"]').forEach(function (i) { i.checked = i.value === subject; });
    C.unidades.forEach(function (u) {
      var a = $('[data-wa="' + u.id + '"]');
      var q = $('[data-msg="' + u.id + '"]');
      if (a) {
        a.href = whatsappUrl(u, subject);
        a.setAttribute('aria-label', 'Agendar nesta unidade: ' + u.cidade + ', abre o WhatsApp com a mensagem pronta');
      }
      if (q) q.textContent = messageText(u, subject);
    });
  }

  /* ---------- Marca: logo em arquivo, se houver ---------- */
  if (C.marca.logo) {
    var brand = $('[data-brand]');
    brand.innerHTML = '';
    var img = new Image();
    img.src = C.marca.logo; img.alt = C.marca.nome; img.height = 36;
    brand.appendChild(img);
  }
  $$('[data-instagram]').forEach(function (a) { a.href = C.marca.instagram; });
  $$('[data-whatsapp-geral]').forEach(function (a) { a.href = 'https://wa.me/' + C.marca.whatsappPadrao; });

  /* ---------- Outros cuidados (cada um com a própria identidade) ---------- */
  var servicesEl = $('[data-services]');
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var igIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/></svg>';

  C.servicos.forEach(function (s) {
    var art = document.createElement('article');
    art.id = 'servico-' + s.id;
    var html, action;
    if (s.acao === 'instagram') {
      action = '<a class="btn btn-ghost ig-link" href="' + C.marca.instagram + '" target="_blank" rel="noopener">' + igIcon + esc(s.botao) + '</a>';
    } else {
      action = '<a class="btn btn-primary" href="#unidades" data-agendar="geral">' + esc(s.botao) + '</a>';
    }
    if (s.visual === 'editorial') {
      art.className = 'service service-editorial';
      html = '<div class="service-body">' +
        '<h3>' + esc(s.titulo) + '</h3><p>' + esc(s.texto) + '</p>' +
        '<ol class="tips">' + (C.orientacoes || []).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ol>' +
        '<p class="tips-note">Orientações gerais. Para o seu caso, converse com a equipe na avaliação.</p>' +
        action + '</div>';
    } else {
      art.className = 'service service-foto';
      var media = s.foto
        ? '<figure class="service-photo"><img src="' + esc(s.foto) + '" width="1200" height="900" loading="lazy" decoding="async" alt="' + esc(s.alt || '') + '"></figure>'
        : '<figure class="service-photo"><div class="photo-slot">' +
          '<svg aria-hidden="true" viewBox="0 0 24 24" width="30" height="30"><path d="M4 8h3l1.6-2.2h6.8L17 8h3v11H4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="12" cy="13.2" r="3.4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>' +
          '<span>Foto do atendimento</span><small>Espaço para uma foto autorizada da clínica (config.js → foto)</small></div></figure>';
      html = media + '<div class="service-body"><h3>' + esc(s.titulo) + '</h3><p>' + esc(s.texto) + '</p>' + action + '</div>';
    }
    art.innerHTML = html;
    servicesEl.appendChild(art);
  });

  /* ---------- Unidades ---------- */
  var unitsEl = $('[data-units]');
  var footUnits = $('[data-footer-units]');
  C.unidades.forEach(function (u) {
    var el = document.createElement('article');
    el.className = 'unit'; el.id = 'unidade-' + u.id;
    el.innerHTML =
      '<p class="eyebrow">Unidade</p>' +
      '<h3>' + esc(u.cidade) + '</h3>' +
      '<address>' + esc(u.endereco) + '<br><span class="uf">' + esc(u.cidadeUf) + '</span></address>' +
      '<div class="actions">' +
      '<a class="btn btn-primary" data-wa="' + u.id + '" target="_blank" rel="noopener" href="' + whatsappUrl(u, 'geral') + '">Agendar nesta unidade</a>' +
      '<a class="btn btn-ghost" target="_blank" rel="noopener" href="' + routeUrl(u) + '" aria-label="Ver rota até a unidade ' + esc(u.cidade) + '">Ver rota</a>' +
      '</div>' +
      '<details><summary>Ver a mensagem que vai abrir</summary><blockquote data-msg="' + u.id + '"></blockquote></details>';
    unitsEl.appendChild(el);
    var li = document.createElement('li');
    li.innerHTML = '<strong>' + esc(u.cidade) + '</strong><br>' + esc(u.endereco) + ' — ' + esc(u.cidadeUf);
    footUnits.appendChild(li);
  });

  $$('input[name="assunto"]').forEach(function (i) {
    i.addEventListener('change', function () { if (i.checked) setSubject(i.value); });
  });

  // Qualquer botão "Agendar" define o assunto antes de levar às unidades
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-agendar]');
    if (!a) return;
    setSubject(a.getAttribute('data-agendar'));
    var units = $$('.unit');
    units.forEach(function (u) { u.classList.remove('is-flash'); void u.offsetWidth; u.classList.add('is-flash'); });
    setTimeout(function () { units.forEach(function (u) { u.classList.remove('is-flash'); }); }, 1800);
  });
  setSubject('geral');

  /* ---------- Cena #cuidados: aproximação até a unha ---------- */
  var scene = $('.scene');
  var unhaImg = $('[data-unha-img]');
  var panel = $('[data-scene-panel]');
  var sceneCopy = $('[data-scene-overview]');
  var panelTitle = $('[data-panel-title]');
  var openers = $$('[data-nail-open]');
  var lastOpener = null;
  var waIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"><path d="M12 3.2a8.7 8.7 0 0 0-7.5 13.1L3.3 20.8l4.6-1.2A8.7 8.7 0 1 0 12 3.2z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M9 8.6c.2-.4.5-.4.8-.4h.5c.2 0 .4 0 .5.4l.7 1.6c0 .2 0 .4-.1.5l-.5.6c-.1.1-.2.3 0 .5.6 1 1.4 1.8 2.5 2.3.2.1.4.1.5-.1l.6-.7c.2-.2.3-.2.5-.1l1.6.8c.2.1.3.2.3.4 0 .7-.5 1.6-1.4 1.8-.9.2-2.2 0-4-1.1-1.6-1-2.8-2.5-3.2-3.5-.5-1.1-.2-2.1.2-2.6z" fill="currentColor"/></svg>';

  // Botões Campinas / Barueri: WhatsApp com o assunto "unha encravada"
  var panelUnits = $('[data-panel-units]');
  C.unidades.forEach(function (u) {
    var a = document.createElement('a');
    a.className = 'btn btn-primary';
    a.href = whatsappUrl(u, 'unha');
    a.target = '_blank'; a.rel = 'noopener';
    a.setAttribute('data-wa-unha', u.id);
    a.setAttribute('aria-label', u.cidade + ': abrir o WhatsApp para agendar avaliação de unha encravada nesta unidade');
    a.innerHTML = waIcon + '<span>' + esc(u.cidade) + '</span>';
    panelUnits.appendChild(a);
  });

  // O close é carregado quando a cena se aproxima da tela (não disputa com a abertura)
  var unhaReady = null;
  function loadUnha() {
    if (unhaReady) return unhaReady;
    $$('source[data-srcset]', scene).forEach(function (el) { el.srcset = el.getAttribute('data-srcset'); });
    unhaImg.srcset = unhaImg.getAttribute('data-srcset');
    unhaImg.src = unhaImg.getAttribute('data-src');
    unhaReady = unhaImg.decode ? unhaImg.decode().catch(function () {}) : Promise.resolve();
    return unhaReady;
  }
  if ('IntersectionObserver' in window) {
    var pre = new IntersectionObserver(function (en) {
      if (en[0].isIntersecting) { loadUnha(); pre.disconnect(); }
    }, { rootMargin: '800px 0px' });
    pre.observe(scene);
  } else { loadUnha(); }

  function isOpen() { return scene.getAttribute('data-state') === 'detail'; }

  function openDetail(e) {
    if (isOpen()) return;
    lastOpener = (e && e.currentTarget) || openers[0];
    // Garante a cena inteira na tela antes de aproximar
    var r = scene.getBoundingClientRect();
    if (Math.abs(r.top) > 4 && r.height <= window.innerHeight + 4) {
      window.scrollTo({ top: window.scrollY + r.top, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    }
    var done = false;
    var go = function () {
      if (done) return; done = true;
      scene.setAttribute('data-state', 'detail');
      panel.hidden = false;
      sceneCopy.setAttribute('aria-hidden', 'true');
      openers.forEach(function (b) { b.setAttribute('aria-expanded', 'true'); });
      setTimeout(function () { panelTitle.focus({ preventScroll: true }); }, reduceMotion.matches ? 0 : 320);
    };
    // espera o close decodificar (no máximo 600 ms) para a troca não piscar
    loadUnha().then(go);
    setTimeout(go, 600);
  }

  function closeDetail(refocus) {
    if (!isOpen()) return;
    scene.setAttribute('data-state', 'overview');
    panel.hidden = true;
    sceneCopy.removeAttribute('aria-hidden');
    openers.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (refocus !== false && lastOpener) lastOpener.focus({ preventScroll: true });
  }

  openers.forEach(function (b) { b.addEventListener('click', openDetail); });
  $('[data-nail-close]').addEventListener('click', function () { closeDetail(true); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDetail(true); });

  /* ---------- Barra fixa no celular ---------- */
  var bar = $('[data-mobile-bar]');
  var barLink = bar.querySelector('a');
  if ('IntersectionObserver' in window) {
    var heroVisible = true, sceneVisible = false, unitsVisible = false, footerVisible = false;
    function update() {
      // some na abertura, na cena #cuidados (que tem a própria ação), nas unidades e no rodapé
      var show = !heroVisible && !sceneVisible && !unitsVisible && !footerVisible;
      bar.classList.toggle('is-visible', show);
      bar.setAttribute('aria-hidden', String(!show));
      barLink.tabIndex = show ? 0 : -1;
    }
    new IntersectionObserver(function (en) { heroVisible = en[0].isIntersecting; update(); }, { threshold: 0.15 }).observe($('.hero .actions'));
    new IntersectionObserver(function (en) { sceneVisible = en[0].isIntersecting; update(); }, { rootMargin: '0px 0px -25% 0px' }).observe(scene);
    new IntersectionObserver(function (en) { unitsVisible = en[0].isIntersecting; update(); }, { rootMargin: '0px 0px -30% 0px' }).observe($('#unidades'));
    new IntersectionObserver(function (en) { footerVisible = en[0].isIntersecting; update(); }).observe($('.site-footer'));
  }
})();
