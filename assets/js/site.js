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

  /* ---------- Serviços ---------- */
  var servicesEl = $('[data-services]');
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  C.servicos.forEach(function (s) {
    var art = document.createElement('article');
    art.className = 'service' + (s.destaque ? ' is-featured' : '');
    art.id = 'servico-' + s.id;
    var media = s.imagem
      ? '<div class="service-media"><img src="' + s.imagem + '-1200.webp" srcset="' + s.imagem + '-800.webp 800w, ' + s.imagem + '-1200.webp 1200w" sizes="' + (s.destaque ? '(min-width: 900px) 58vw, 92vw' : '(min-width: 900px) 46vw, 92vw') + '" width="1200" height="900" loading="lazy" decoding="async" alt="' + esc(s.alt || '') + '"></div>'
      : '';
    var action;
    if (s.acao === 'orientacoes') {
      action = '<button type="button" class="btn btn-ghost" aria-expanded="false" aria-controls="dicas-' + s.id + '" data-tips>' + esc(s.botao) + '</button>' +
        '<div class="tips-wrap" id="dicas-' + s.id + '" hidden>' +
        '<ul class="tips">' + C.orientacoes.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' +
        '<p class="tips-note">Orientações gerais. Para o seu caso, fale com a equipe na avaliação.</p>' +
        '<a class="text-button" href="' + C.marca.instagram + '" target="_blank" rel="noopener">Ver mais no Instagram ' + C.marca.instagramUsuario + '</a>' +
        '</div>';
    } else if (s.acao === 'instagram') {
      action = '<a class="btn btn-ghost" href="' + C.marca.instagram + '" target="_blank" rel="noopener">' + esc(s.botao) + '</a>';
    } else {
      action = '<a class="btn ' + (s.destaque ? 'btn-primary' : 'btn-ghost') + '" href="#unidades" data-agendar="' + (s.acao === 'unha' ? 'unha' : 'geral') + '">' + esc(s.botao) + '</a>';
    }
    art.innerHTML = media +
      '<div class="service-body">' +
      (s.destaque ? '<span class="service-tag">Tema do Instagram @podo_vip</span>' : '') +
      '<h3>' + esc(s.titulo) + '</h3><p>' + esc(s.texto) + '</p>' + action + '</div>';
    servicesEl.appendChild(art);
  });

  $$('[data-tips]').forEach(function (b) {
    b.addEventListener('click', function () {
      var box = document.getElementById(b.getAttribute('aria-controls'));
      var open = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', String(!open));
      box.hidden = open;
      b.textContent = open ? 'Ver orientações' : 'Ocultar orientações';
    });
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

  /* ---------- Toque na unha ---------- */
  var hero = $('.hero');
  var visual = $('[data-visual]');
  var stage = $('[data-stage]');
  var macro = $('[data-macro]');
  var panel = $('[data-panel]');
  var overview = $('[data-overview]');
  var panelTitle = $('[data-panel-title]');
  var openers = $$('[data-nail-open]');
  var lastOpener = null;

  function loadMacro() {
    if (macro.src) return;
    macro.src = macro.getAttribute('data-src');
    var done = function () { macro.classList.add('is-ready'); };
    if (macro.decode) macro.decode().then(done, done); else macro.onload = done;
  }
  // Carrega o macro logo depois da página, sem disputar com a imagem principal
  window.addEventListener('load', function () {
    (window.requestIdleCallback || function (f) { setTimeout(f, 300); })(loadMacro);
  });

  // Altura do texto da abertura (o palco do celular se posiciona abaixo dele)
  function measureCopy() {
    var h = overview.getBoundingClientRect().bottom - hero.getBoundingClientRect().top;
    hero.style.setProperty('--copy-h', Math.round(h + 6) + 'px');
  }
  measureCopy();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(measureCopy);

  function zoomTransform() {
    var mobile = window.innerWidth < 900;
    var zoom = 3.5;
    var v = visual.getBoundingClientRect();
    // posição da unha na tela, sem transformação
    var prev = stage.style.transform; stage.style.transform = 'none';
    var s = stage.getBoundingClientRect();
    stage.style.transform = prev;
    var cs = getComputedStyle(visual);
    var nx = s.left + s.width * parseFloat(cs.getPropertyValue('--nx')), ny = s.top + s.height * parseFloat(cs.getPropertyValue('--ny'));
    var tx = v.left + v.width * 0.5 - nx;
    var ty;
    if (mobile) {
      var p = panel.getBoundingClientRect();
      var avail = p.top - v.top;
      ty = v.top + avail * 0.5 - ny;   // unha centrada no espaço acima do painel
      // zoom pelo espaço livre: a unha ocupa cerca de metade da altura disponível
      zoom = Math.max(2.6, Math.min(3.6, 0.5 * avail / (0.074 * s.width)));
    } else {
      ty = v.top + v.height * 0.48 - ny;
    }
    return 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + zoom + ')';
  }

  function openDetail(e) {
    lastOpener = e && e.currentTarget || openers[0];
    loadMacro();
    hero.setAttribute('data-state', 'detail');
    stage.style.transform = zoomTransform();
    panel.hidden = false;
    overview.setAttribute('aria-hidden', 'true');
    openers.forEach(function (b) { b.setAttribute('aria-expanded', 'true'); });
    // No celular, garante que painel e unha fiquem à vista
    var top = hero.getBoundingClientRect().top;
    if (top < -4) window.scrollTo({ top: window.scrollY + top, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    setTimeout(function () { panelTitle.focus({ preventScroll: true }); }, reduceMotion.matches ? 0 : 340);
  }

  function closeDetail(refocus) {
    if (hero.getAttribute('data-state') !== 'detail') return;
    hero.setAttribute('data-state', 'overview');
    stage.style.transform = '';
    panel.hidden = true;
    overview.removeAttribute('aria-hidden');
    openers.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (refocus !== false && lastOpener) lastOpener.focus({ preventScroll: true });
  }

  openers.forEach(function (b) { b.addEventListener('click', openDetail); });
  $('[data-nail-close]').addEventListener('click', function () { closeDetail(true); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDetail(true); });
  window.addEventListener('resize', function () {
    measureCopy();
    if (hero.getAttribute('data-state') === 'detail') {
      stage.style.transition = 'none';
      stage.style.transform = zoomTransform();
      void stage.offsetWidth; stage.style.transition = '';
    }
  });
  // O botão "Agendar avaliação" do painel também volta o pé ao normal ao sair da abertura
  $('[data-panel] [data-agendar]').addEventListener('click', function () {
    setTimeout(function () { closeDetail(false); }, 600);
  });

  /* ---------- Barra fixa no celular ---------- */
  var bar = $('[data-mobile-bar]');
  var barLink = bar.querySelector('a');
  if ('IntersectionObserver' in window) {
    var heroVisible = true, unitsVisible = false, footerVisible = false;
    function update() {
      var show = !heroVisible && !unitsVisible && !footerVisible;
      bar.classList.toggle('is-visible', show);
      bar.setAttribute('aria-hidden', String(!show));
      barLink.tabIndex = show ? 0 : -1;
    }
    new IntersectionObserver(function (en) { heroVisible = en[0].isIntersecting; update(); }, { threshold: 0.15 }).observe($('.hero .actions'));
    new IntersectionObserver(function (en) { unitsVisible = en[0].isIntersecting; update(); }, { rootMargin: '0px 0px -30% 0px' }).observe($('#unidades'));
    new IntersectionObserver(function (en) { footerVisible = en[0].isIntersecting; update(); }).observe($('.site-footer'));
  }
})();
