// Hover, tap and keyboard for the bars and the call-graph drawings. The page reads the same without it.
(function () {
  'use strict';

  // ---- Bars: one note that says what the measure counts.
  var tip = document.createElement('div');
  tip.className = 'tip';
  tip.setAttribute('role', 'tooltip');
  tip.hidden = true;
  document.body.appendChild(tip);
  var shownFor = null, shownAt = 0;

  function line(cls, text) {
    var p = document.createElement('p');
    p.className = cls;
    p.textContent = text;
    return p;
  }
  function show(row) {
    if (shownFor && shownFor !== row) shownFor.classList.remove('on');
    if (shownFor !== row) shownAt = performance.now();
    shownFor = row;
    tip.replaceChildren(line('tip-name', row.dataset.name), line('tip-values', row.dataset.values), line('tip-means', row.dataset.tip));
    tip.hidden = false;
    var r = row.getBoundingClientRect();
    var w = tip.offsetWidth, h = tip.offsetHeight, gap = 8;
    var left = Math.max(gap, Math.min(r.left, window.innerWidth - w - gap));
    var top = r.top - h - gap;
    if (top < gap) top = Math.min(r.bottom + gap, window.innerHeight - h - gap);
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
    row.classList.add('on');
  }
  function hide() {
    if (shownFor) shownFor.classList.remove('on');
    shownFor = null;
    tip.hidden = true;
  }
  document.querySelectorAll('.brow[data-tip]').forEach(function (row) {
    row.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') show(row); });
    row.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hide(); });
    row.addEventListener('focus', function () { show(row); });
    row.addEventListener('blur', hide);
    row.addEventListener('click', function (e) {
      e.stopPropagation();
      if (shownFor === row && performance.now() - shownAt > 400) hide(); else show(row);
    });
  });
  document.addEventListener('click', hide);
  window.addEventListener('scroll', hide, { passive: true });
  window.addEventListener('resize', hide);

  // ---- Drawings: a dot shows the calls it makes and the calls that reach it.
  function plural(n, one, many) { return n + ' ' + (n === 1 ? one : many); }

  document.querySelectorAll('.bowl svg').forEach(function (svg) {
    var dots = Array.prototype.slice.call(svg.querySelectorAll('.fn'));
    var probe = svg.parentNode.querySelector('.probe');
    var ring = svg.querySelector('.at');
    var at = {};
    dots.forEach(function (d, i) { at[d.getAttribute('cx') + ' ' + d.getAttribute('cy')] = i; });
    var calls = Array.prototype.slice.call(svg.querySelectorAll('.call')).map(function (path) {
      var m = /^M(\S+) (\S+)Q0 0 (\S+) (\S+)$/.exec(path.getAttribute('d'));
      return m ? { path: path, from: at[m[1] + ' ' + m[2]], to: at[m[3] + ' ' + m[4]], out: path.classList.contains('out') } : null;
    }).filter(function (c) { return c && c.from !== undefined && c.to !== undefined; });
    var current = -1;

    function clear() {
      current = -1;
      svg.classList.remove('on');
      svg.querySelectorAll('.hit').forEach(function (n) { n.classList.remove('hit'); });
      probe.textContent = probe.dataset.rest;
    }
    function select(i) {
      if (i === current) return;
      clear();
      current = i;
      var made = 0, got = 0, across = 0;
      calls.forEach(function (c) {
        if (c.from !== i && c.to !== i) return;
        c.path.classList.add('hit');
        dots[c.from].classList.add('hit');
        dots[c.to].classList.add('hit');
        if (c.from === i) made += 1;
        if (c.to === i) got += 1;
        if (c.out) across += 1;
      });
      dots[i].classList.add('hit');
      ring.setAttribute('cx', dots[i].getAttribute('cx'));
      ring.setAttribute('cy', dots[i].getAttribute('cy'));
      svg.classList.add('on');
      var said = dots[i].dataset.n + ' calls ' + plural(made, 'function', 'functions') + ' and is called by ' + got;
      probe.textContent = said + '.' + (made + got === 0 ? '' : ' ' + (across === 0 ? 'None' : across) + ' of these calls ' + (across === 1 ? 'is' : 'are') + ' between files.');
    }
    function nearest(e, reach) {
      var m = svg.getScreenCTM();
      if (!m) return -1;
      var p = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
      var best = -1, bestD = reach * reach;
      dots.forEach(function (d, i) {
        var dx = d.cx.baseVal.value - p.x, dy = d.cy.baseVal.value - p.y, dd = dx * dx + dy * dy;
        if (dd < bestD) { bestD = dd; best = i; }
      });
      return best;
    }
    svg.addEventListener('pointermove', function (e) {
      var i = nearest(e, e.pointerType === 'mouse' ? 16 : 30);
      if (i >= 0) select(i); else if (e.pointerType === 'mouse') clear();
    });
    svg.addEventListener('pointerdown', function (e) {
      var i = nearest(e, e.pointerType === 'mouse' ? 16 : 30);
      if (i >= 0) select(i); else clear();
    });
    svg.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') clear(); });
    svg.addEventListener('focus', function () { if (svg.matches(':focus-visible') && current < 0) select(0); });
    svg.addEventListener('blur', clear);
    svg.addEventListener('keydown', function (e) {
      var step = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
      if (e.key === 'Escape') { clear(); return; }
      if (!step) return;
      e.preventDefault();
      select(((current < 0 ? 0 : current + step) + dots.length) % dots.length);
    });
  });

  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
})();
