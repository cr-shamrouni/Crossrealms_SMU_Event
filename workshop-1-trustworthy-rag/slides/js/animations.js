/* Slide animations: one paused GSAP timeline per slide (keyed by data-anim),
   with labels s0..sN seeked to whenever Reveal shows or hides a fragment. */
(function () {
  'use strict';

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var printing = /print-pdf/i.test(window.location.search);
  var SVGNS = document.querySelector('svg').namespaceURI;
  var B = {};     // builders: (root, tl) => adds tweens and labels s0..sN
  var PRE = {};   // prebuilders: (root) => generates repetitive markup once

  // ---------- small helpers ----------
  function A(root, sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); }
  function L(tl, n) { tl.addLabel('s' + n); }
  function el(parent, tag, attrs, text) {
    var n = document.createElementNS(SVGNS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text !== undefined) n.textContent = text;
    parent.appendChild(n);
    return n;
  }
  function icon(parent, id, x, y, size, color) {
    var u = el(parent, 'use', { x: x, y: y, width: size, height: size });
    u.setAttribute('href', '#' + id);
    u.setAttribute('color', color);
    return u;
  }
  function mark(kind) {
    // Small inline badge: y = blue check, n = orange cross, - = not scored, ~ = changed between runs.
    if (kind === '-') return '<span class="tiny">not scored</span>';
    if (kind === '~') return '<span class="tiny" style="color:#C0782E">varies by run</span>';
    var bg = kind === 'y' ? '#0863AA' : '#F2A654';
    var fg = kind === 'y' ? '#FFFFFF' : '#000000';
    var id = kind === 'y' ? 'i-check' : 'i-x';
    return '<svg width="44" height="44" viewBox="0 0 44 44" style="vertical-align:middle">' +
      '<rect width="44" height="44" rx="8" fill="' + bg + '"/>' +
      '<use href="#' + id + '" x="6" y="6" width="32" height="32" color="' + fg + '"/></svg>';
  }
  var IN = { autoAlpha: 1, duration: 0.45 };
  function rise(tl, targets, pos, stagger) {
    tl.fromTo(targets, { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.6, stagger: stagger || 0.12, ease: 'power2.out' }, pos);
  }

  // ---------- generic slide types ----------
  B.title = function (r, tl) { rise(tl, A(r, '.a-in'), 0, 0.15); L(tl, 0); };
  B.divider = function (r, tl) { rise(tl, A(r, '.a-in'), 0, 0.15); L(tl, 0); };
  B.demo = function (r, tl) { rise(tl, A(r, '.a-in, .a-row'), 0, 0.08); L(tl, 0); };
  B.lab = function (r, tl) {
    rise(tl, A(r, '.a-in'), 0, 0.06);
    tl.fromTo(A(r, '.timer .a-bar'), { scaleX: 0 }, { scaleX: 1, transformOrigin: '0% 50%', duration: 1.2, ease: 'power1.inOut' }, '-=0.3');
    L(tl, 0);
  };

  // ---------- 2. confident wrong answer ----------
  B.wrong = function (r, tl) {
    rise(tl, A(r, '.a-q'), 0);
    L(tl, 0);
    tl.to(A(r, '.a-line'), { autoAlpha: 1, duration: 0.35, stagger: 0.3 });
    L(tl, 1);
    tl.fromTo(A(r, '.stamp'), { autoAlpha: 0, scale: 1.6, rotation: -14 }, { autoAlpha: 1, scale: 1, rotation: -6, duration: 0.45, ease: 'back.out(2)' });
    L(tl, 2);
    tl.to(A(r, '.a-note'), IN);
    L(tl, 3);
  };

  // ---------- 3. quote ----------
  B.quote = function (r, tl) {
    tl.fromTo(A(r, '.q .w'), { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.5, stagger: 0.06, ease: 'power2.out' });
    L(tl, 0);
    tl.to(A(r, '.after'), IN);
    L(tl, 1);
  };

  // ---------- 4. agenda timeline ----------
  var AGENDA = [
    ['0:00 to 0:15', 'How it works, including context rot', 0, 15, 'fill-l'],
    ['0:15 to 0:25', 'Demo: the naive agent fails', 15, 10, 'fill-l'],
    ['0:25 to 0:45', 'Part 1 · The agent loop', 25, 20, 'fill-b'],
    ['0:45 to 1:05', 'Part 2 · Gate · Part 3 · Fencing', 45, 20, 'fill-b'],
    ['1:05 to 1:20', 'Part 4 · Citations · memory policy', 65, 15, 'fill-b'],
    ['1:20 to 1:35', 'Part 5 · Evaluation', 80, 15, 'fill-b'],
    ['1:35 to 1:50', 'Advanced guardrail system', 95, 15, 'fill-l'],
    ['1:50 to 2:00', 'Tracing, scorecard, checklist, questions', 110, 10, 'fill-l']
  ];
  PRE.agenda = function (r) {
    var svg = r.querySelector('.agenda-svg'), x0 = 1000, k = 680 / 120;
    ['0:00', '0:30', '1:00', '1:30', '2:00'].forEach(function (t, i) {
      var x = x0 + i * 30 * k;
      el(svg, 'line', { x1: x, y1: 30, x2: x, y2: 700, 'class': 'ln' });
      el(svg, 'text', { x: x, y: 20, 'class': 's g c' }, t);
    });
    AGENDA.forEach(function (a, i) {
      var y = 46 + i * 82, g = el(svg, 'g', { 'class': 'a-row' });
      el(g, 'text', { x: 0, y: y + 40, 'class': 'md bl' }, a[0]);
      el(g, 'text', { x: 220, y: y + 40 }, a[1]);
      el(g, 'line', { x1: 0, y1: y + 68, x2: 960, y2: y + 68, 'class': 'ln' });
      el(svg, 'rect', { x: x0 + a[2] * k, y: y + 10, width: a[3] * k - 4, height: 44, rx: 4, 'class': 'a-gb ' + a[4] });
    });
  };
  B.agenda = function (r, tl) {
    var rows = A(r, '.a-row'), bars = A(r, '.a-gb');
    tl.fromTo(rows, { autoAlpha: 0, x: -20 }, { autoAlpha: 1, x: 0, duration: 0.4, stagger: 0.12 }, 0);
    tl.fromTo(bars, { scaleX: 0 }, { scaleX: 1, transformOrigin: '0% 50%', duration: 0.4, stagger: 0.12, ease: 'power2.out' }, 0.15);
    L(tl, 0);
  };

  // ---------- 6. how an LLM answers ----------
  B.llm = function (r, tl) {
    var bars = A(r, '.a-bar'), pick = r.querySelector('.a-pick');
    gsap.set(bars, { scaleY: 0, transformOrigin: '50% 100%' });
    gsap.set(pick, { x: -138, y: -75, scale: 0.6, transformOrigin: '50% 50%' });
    L(tl, 0);
    tl.to(A(r, '.a-tok'), { autoAlpha: 1, duration: 0.3, stagger: 0.35 });
    tl.to(A(r, '.a-slot'), IN);
    L(tl, 1);
    tl.to(A(r, '.a-chart-t, .a-bl, .a-temp'), IN);
    tl.to(bars, { scaleY: 1, duration: 0.6, stagger: 0.08 }, '<');
    tl.to(A(r, '.a-pa'), IN);
    L(tl, 2);
    tl.to(bars[0], { fill: '#0863AA', duration: 0.3 });
    tl.to(pick, { x: 0, y: 0, scale: 1, autoAlpha: 1, duration: 0.6, ease: 'power2.inOut' });
    tl.to(A(r, '.a-slot'), { autoAlpha: 0, duration: 0.2 }, '<0.4');
    tl.to(A(r, '.a-tail'), IN);
    L(tl, 3);
    tl.to(r.querySelector('.a-knob'), { x: 90, duration: 0.4 });
    tl.to(A(r, '.a-t0'), { autoAlpha: 0, duration: 0.2 }, '<');
    tl.to(A(r, '.a-t1'), IN, '<0.2');
    tl.to(bars[0], { fill: '#CBCBCB', duration: 0.3 }, '<');
    tl.to(A(r, '.a-pa'), { autoAlpha: 0, duration: 0.2 }, '<');
    [1.060, 0.938, 0.873, 0.817].forEach(function (s, i) { tl.to(bars[i], { scaleY: s, duration: 0.6 }, '<'); });
    tl.to(A(r, '.a-pb'), IN);
    L(tl, 4);
    tl.to(bars[3], { fill: '#66B5F2', duration: 0.3 });
    tl.to(A(r, '.a-run2'), IN);
    L(tl, 5);
  };

  // ---------- 7. stateless ----------
  B.stateless = function (r, tl) {
    var hist = A(r, '.a-hist');
    gsap.set(hist, { x: -920 });
    L(tl, 0);
    tl.to(A(r, '.a-div, .a-c2'), IN);
    L(tl, 1);
    tl.to(A(r, '.a-bad'), IN);
    L(tl, 2);
    tl.to(hist, { x: 0, autoAlpha: 1, duration: 0.8, stagger: 0.2, ease: 'power2.inOut' });
    tl.to(A(r, '.a-bad'), { autoAlpha: 0, duration: 0.3 });
    tl.to(A(r, '.a-good, .a-cap'), IN, '<');
    L(tl, 3);
  };

  // ---------- 8. context window ----------
  B.context = function (r, tl) {
    var lays = A(r, '.a-lay'), over = r.querySelector('.a-over'), q = r.querySelector('.a-q');
    gsap.set(lays, { y: -40 });
    gsap.set(over, { y: -40 });
    L(tl, 0);
    lays.forEach(function (l, i) { tl.to(l, { autoAlpha: 1, y: 0, duration: 0.5, ease: 'power2.out' }); L(tl, i + 1); });
    tl.to(over, { autoAlpha: 1, y: 0, duration: 0.5 });
    tl.to(q, { y: 134, duration: 0.6, ease: 'power2.inOut' }, '<');
    tl.to(A(r, '.a-cut'), IN);
    L(tl, 6);
    tl.to([over, r.querySelector('.a-cut')], { autoAlpha: 0, duration: 0.3 });
    tl.to(q, { y: 0, duration: 0.5 }, '<');
    tl.to(A(r, '.a-mid'), { autoAlpha: 0.25, duration: 0.6 });
    tl.to(A(r, '.a-att'), IN, '<');
    L(tl, 7);
  };

  // ---------- 9. RAG pipeline ----------
  B.rag = function (r, tl) {
    var chunks = A(r, '.a-chunk'), pts = A(r, '.a-pt'), nb = [pts[0], pts[1], pts[6]];
    gsap.set(chunks, { x: -230 });
    gsap.set(r.querySelector('.a-qpt'), { y: 440 });
    gsap.set(A(r, '.a-ctx'), { x: -260 });
    L(tl, 0);
    tl.to(A(r, '.a-lab1'), IN);
    tl.to(chunks, { x: 0, autoAlpha: 1, duration: 0.4, stagger: 0.05 }, '<');
    L(tl, 1);
    chunks.forEach(function (c, i) {
      var cx = +c.getAttribute('x') + 75, cy = +c.getAttribute('y') + 20;
      var px = +pts[i].getAttribute('cx'), py = +pts[i].getAttribute('cy');
      tl.to(c, { x: px - cx, y: py - cy, scale: 0.15, transformOrigin: '50% 50%', duration: 0.7, ease: 'power2.inOut' }, i * 0.06 + tl.labels.s1);
      tl.to(c, { autoAlpha: 0, duration: 0.15 }, '>-0.1');
      tl.to(pts[i], { autoAlpha: 1, duration: 0.2 }, '<');
    });
    L(tl, 2);
    tl.to(A(r, '.a-q'), IN);
    tl.to(r.querySelector('.a-qpt'), { y: 0, autoAlpha: 1, duration: 0.7, ease: 'power2.inOut' });
    L(tl, 3);
    tl.to(A(r, '.a-nbr'), IN);
    tl.to(nb, { fill: '#0863AA', scale: 1.4, transformOrigin: '50% 50%', duration: 0.4 }, '<');
    L(tl, 4);
    tl.to(A(r, '.a-ctx'), { x: 0, autoAlpha: 1, duration: 0.6, stagger: 0.15 });
    L(tl, 5);
    tl.to(A(r, '.a-ans'), IN);
    L(tl, 6);
  };

  // ---------- 10. tool calling ----------
  B.tools = function (r, tl) {
    L(tl, 0);
    A(r, '.a-msg').forEach(function (m, i) {
      tl.to(m, { autoAlpha: 1, duration: 0.3 });
      A(m, '.a-ar').forEach(function (ln, j) {
        var x1 = ln.getAttribute('x1'), x2 = ln.getAttribute('x2');
        gsap.set(ln, { attr: { x2: x1 } });
        tl.to(ln, { attr: { x2: x2 }, duration: 0.6, ease: 'power2.inOut' }, j ? '<0.3' : '<');
      });
      L(tl, i + 1);
    });
  };

  // ---------- 11. agent loop ----------
  B.loop = function (r, tl) {
    var orbit = r.querySelector('.a-orbit'), cnt = r.querySelector('.a-cnt'), stops = A(r, '.a-stop');
    gsap.set(orbit, { rotation: 0, svgOrigin: '420 360' });
    L(tl, 0);
    tl.to(orbit, { rotation: 360, duration: 1.8, ease: 'power1.inOut' });
    tl.to(cnt, { textContent: 1, snap: { textContent: 1 }, duration: 0.2 }, '<0.2');
    tl.to(A(r, '.a-act1'), IN, '<0.5');
    tl.to(A(r, '.a-obs'), IN, '<0.6');
    L(tl, 1);
    tl.to(orbit, { rotation: 1080, duration: 2.2, ease: 'none' });
    tl.to(cnt, { textContent: 3, snap: { textContent: 1 }, duration: 2.0, ease: 'none' }, '<');
    L(tl, 2);
    tl.to(stops[0], IN);
    L(tl, 3);
    tl.to(orbit, { rotation: 2160, duration: 2.2, ease: 'none' });
    tl.to(cnt, { textContent: 6, snap: { textContent: 1 }, duration: 2.0, ease: 'none' }, '<');
    tl.to(stops[1], IN);
    L(tl, 4);
    tl.to(A(r, '.a-act1'), { autoAlpha: 0, duration: 0.2 });
    tl.to(A(r, '.a-act2'), IN);
    tl.to(stops[2], IN, '<');
    L(tl, 5);
  };

  // ---------- 13. the harness ----------
  B.harness = function (r, tl) {
    var comps = A(r, '.a-comp'), conns = A(r, '.a-conn line');
    comps.forEach(function (c, i) {
      var dx = conns[i].getAttribute('x2') - 840, dy = conns[i].getAttribute('y2') - 380;
      gsap.set(c, { x: dx * 0.3, y: dy * 0.3, scale: 0.85, transformOrigin: '50% 50%' });
    });
    L(tl, 0);
    comps.forEach(function (c, i) {
      tl.to(conns[i], { autoAlpha: 1, duration: 0.3 });
      tl.to(c, { x: 0, y: 0, scale: 1, autoAlpha: 1, duration: 0.6, ease: 'back.out(1.4)' }, '<');
      L(tl, i + 1);
    });
    tl.to(A(r, '.a-hring'), { autoAlpha: 1, duration: 0.6 });
    tl.to(A(r, '.a-hcap'), IN, '<0.2');
    L(tl, 8);
  };

  // ---------- 15. tools: timeout ----------
  function revealGroup(tl, g) {
    var kids = Array.prototype.slice.call(g.children);
    gsap.set(kids, { autoAlpha: 0 });
    tl.set(g, { autoAlpha: 1 });
    tl.to(kids, { autoAlpha: 1, duration: 0.3, stagger: 0.06 });
  }
  B.toolfail = function (r, tl) {
    L(tl, 0);
    revealGroup(tl, r.querySelector('.a-row1'));
    L(tl, 1);
    revealGroup(tl, r.querySelector('.a-row2'));
    L(tl, 2);
    tl.fromTo(A(r, '.a-chip'), { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: 0.35, stagger: 0.1 });
    L(tl, 3);
  };

  // ---------- 16. validation ----------
  B.validate = function (r, tl) {
    L(tl, 0);
    A(r, '.a-v').forEach(function (v, i) { revealGroup(tl, v); L(tl, i + 1); });
  };

  // ---------- 21. retrieval: boilerplate pushes the runbook out ----------
  var RANK = [
    // name, generic, ranks [A,B,C], scores [A,B,C]. Measured with all-MiniLM-L6-v2 on the workshop corpus.
    ['runbook_unusual_country', 0, [2, 3, 1], [0.40, 0.40, 0.40]],
    ['incident_2026-03-11_spain_consultant', 0, [0, 1, 0], [0.52, 0.52, 0.52]],
    ['technique_valid_accounts', 0, [1, 2, 3], [0.41, 0.41, 0.41]],
    ['generic_soc_procedure', 1, [5, 0, 5], [0, 0.74, 0.74]],
    ['runbook_vpn_bruteforce', 0, [3, 4, 4], [0.39, 0.39, 0.39]],
    ['runbook_password_spraying', 0, [4, 5, 2], [0.34, 0.34, 0.34]]
  ];
  function rowY(k) { return 120 + k * 78; }
  PRE.boiler = function (r) {
    var svg = r.querySelector('svg.gen');
    el(svg, 'rect', { x: 0, y: 0, width: 1680, height: 70, rx: 12, 'class': 'box-t' });
    el(svg, 'text', { x: 24, y: 46 }, 'Question: what should the analyst check for a successful login alert?');
    for (var k = 0; k < 6; k++) el(svg, 'text', { x: 0, y: rowY(k) + 40, 'class': 'b bl' }, String(k + 1));
    el(svg, 'line', { x1: 0, y1: rowY(3) - 9, x2: 1300, y2: rowY(3) - 9, 'class': 'ln-b', 'stroke-dasharray': '10 8' });
    el(svg, 'text', { x: 1320, y: rowY(3) - 2, 'class': 's bl md' }, 'top 3 go to the model');
    RANK.forEach(function (d) {
      var g = el(svg, 'g', { 'class': 'a-r' + (d[1] ? ' a-gen h' : ' a-norm') });
      el(g, 'rect', { x: 50, y: 0, width: 1250, height: 60, rx: 8, 'class': 'box' });
      if (d[0] === 'runbook_unusual_country') {
        el(g, 'rect', { x: 50, y: 0, width: 1250, height: 60, rx: 8, 'class': 'a-hlB box-o h', 'fill-opacity': 0 });
        el(g, 'rect', { x: 50, y: 0, width: 1250, height: 60, rx: 8, 'class': 'a-hlC h', fill: 'none', stroke: '#0863AA', 'stroke-width': 4 });
      }
      el(g, 'text', { x: 70, y: 40, 'class': 'm' }, d[0]);
      if (d[1]) { el(g, 'rect', { x: 470, y: 13, width: 170, height: 34, rx: 17, 'class': 'a-tag box-t h' }); el(g, 'text', { x: 555, y: 38, 'class': 's c a-tag h' }, 'flagged'); }
      el(g, 'rect', { x: 700, y: 14, width: 500, height: 32, rx: 4, 'class': 'a-sbar ' + (d[1] ? 'fill-o' : 'fill-b') });
      ['sa', 'sb', 'sc'].forEach(function (c, i) {
        if (d[3][i]) el(g, 'text', { x: 1220, y: 40, 'class': 's b a-' + c + (i ? ' h' : (d[1] ? ' h' : '')) }, d[3][i].toFixed(2));
      });
    });
    [['Hybrid: BM25 + embeddings', 0, 390], ['Trust metadata', 410, 230], ['Retrieval gate', 660, 230]].forEach(function (c) {
      var g = el(svg, 'g', { 'class': 'a-chip h' });
      el(g, 'rect', { x: c[1], y: 640, width: c[2], height: 60, rx: 30, 'class': 'box-t' });
      el(g, 'text', { x: c[1] + c[2] / 2, y: 678, 'class': 's c' }, c[0]);
    });
  };
  B.boiler = function (r, tl) {
    var rows = A(r, '.a-r');
    rows.forEach(function (g, i) {
      var d = RANK[i];
      gsap.set(g, { y: rowY(d[2][d[1] ? 1 : 0]) });
      gsap.set(g.querySelector('.a-sbar'), { scaleX: d[3][d[1] ? 1 : 0], transformOrigin: '0% 50%' });
    });
    L(tl, 0);
    rows.forEach(function (g, i) {
      var d = RANK[i];
      if (d[1]) {
        tl.to(g, { autoAlpha: 1, duration: 0.4 }, tl.labels.s0 + 0.5);
        tl.to(g.querySelector('.a-sb'), { autoAlpha: 1, duration: 0.3 }, '<');
      } else tl.to(g, { y: rowY(d[2][1]), duration: 0.6, ease: 'power2.inOut' }, tl.labels.s0);
    });
    tl.to(A(r, '.a-hlB'), IN);
    L(tl, 1);
    var t2 = tl.duration();
    rows.forEach(function (g, i) {
      var d = RANK[i];
      tl.to(g, { y: rowY(d[2][2]), duration: 0.7, ease: 'power2.inOut' }, t2 + 0.3);
      tl.to(g.querySelector('.a-sbar'), { scaleX: d[3][2], duration: 0.6 }, t2);
    });
    tl.to(A(r, '.a-sa, .a-sb, .a-hlB'), { autoAlpha: 0, duration: 0.2 }, t2);
    tl.to(A(r, '.a-sc, .a-tag, .a-hlC'), IN, t2 + 0.6);
    L(tl, 2);
    tl.to(A(r, '.a-chip'), { autoAlpha: 1, duration: 0.35, stagger: 0.12 });
    L(tl, 3);
  };

  // ---------- 22. retrieval gate ----------
  var GATE = [
    // Best search scores from Part 2 (all-MiniLM-L6-v2, workshop corpus).
    ['Failed VPN logins from many addresses', 0.76],
    ['Login from a country we have never seen', 0.65],
    ['A process ran from the Temp folder', 0.50],
    ['CVE-2026-31337 exploited: our procedure?', 0.41],
    ['Our ransomware recovery playbook?', 0.23]
  ];
  function route(svg, cls, y, kind, label) {
    var g = el(svg, 'g', { 'class': cls + ' h' });
    el(g, 'rect', { x: 1220, y: y, width: 460, height: 44, rx: 22, 'class': kind });
    el(g, 'text', { x: 1244, y: y + 31, 'class': 's' + (kind === 'fill-b' ? ' w' : '') }, label);
  }
  PRE.gate = function (r) {
    var svg = r.querySelector('svg.gen');
    el(svg, 'text', { x: 0, y: 20, 'class': 's g' }, 'Question');
    el(svg, 'text', { x: 660, y: 20, 'class': 's g' }, 'Best retrieval score');
    el(svg, 'text', { x: 1220, y: 20, 'class': 's g' }, 'Route');
    GATE.forEach(function (d, i) {
      var y = 70 + i * 112, ok = d[1] >= 0.45, lost = ok && d[1] < 0.70;
      el(svg, 'text', { x: 0, y: y + 31, style: 'font-size:26px' }, d[0]);
      el(svg, 'rect', { x: 660, y: y, width: 500 * d[1], height: 44, rx: 4, 'class': 'a-gbar fill-b' });
      // A score just under either floor position would sit on the line, so its label goes inside the bar.
      var inside = [0.45, 0.70].some(function (f) { return d[1] < f && f - d[1] < 0.08; });
      el(svg, 'text', { x: inside ? 648 + 500 * d[1] : 672 + 500 * d[1], y: y + 31,
        'class': 's b a-gs h' + (inside ? ' w e' : '') }, d[1].toFixed(2));
      route(svg, 'a-rn', y, ok ? 'box-t' : 'box-o', ok ? 'model answers' : 'model invents an answer');
      route(svg, 'a-rg' + (lost ? ' a-rg3' : ''), y, ok ? 'box-t' : 'fill-b', ok ? 'model answers' : 'refuse: not covered');
      if (lost) route(svg, 'a-rh', y, 'box-o', 'covered question refused');
    });
    var th = el(svg, 'g', { 'class': 'a-th h' });
    el(th, 'line', { x1: 885, y1: 56, x2: 885, y2: 620, stroke: '#0863AA', 'stroke-width': 4 });
    el(th, 'circle', { cx: 885, cy: 56, r: 14, 'class': 'fill-b' });
    el(th, 'text', { x: 885, y: 656, 'class': 'md bl c a-f45' }, 'floor = 0.45');
    el(th, 'text', { x: 885, y: 656, 'class': 'md bl c a-f70 h' }, 'floor = 0.70');
    el(svg, 'text', { x: 0, y: 712, 'class': 'md bl a-gcap h' }, 'Tune it on the golden set, not by feel.');
  };
  B.gate = function (r, tl) {
    var th = r.querySelector('.a-th');
    tl.fromTo(A(r, '.a-gbar'), { scaleX: 0 }, { scaleX: 1, transformOrigin: '0% 50%', duration: 0.6, stagger: 0.1 }, 0);
    tl.to(A(r, '.a-gs'), { autoAlpha: 1, duration: 0.3, stagger: 0.1 }, 0.4);
    L(tl, 0);
    tl.to(A(r, '.a-rn'), { autoAlpha: 1, duration: 0.3, stagger: 0.12 });
    L(tl, 1);
    tl.fromTo(th, { y: -30 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    L(tl, 2);
    tl.to(A(r, '.a-rn'), { autoAlpha: 0, duration: 0.25 });
    tl.to(A(r, '.a-rg'), { autoAlpha: 1, duration: 0.3, stagger: 0.1 });
    L(tl, 3);
    tl.to(th, { x: 125, duration: 0.8, ease: 'power2.inOut' });
    tl.to(A(r, '.a-f45'), { autoAlpha: 0, duration: 0.2 }, '<');
    tl.to(A(r, '.a-f70'), { autoAlpha: 1, duration: 0.2 }, '<0.3');
    tl.to(A(r, '.a-rg3'), { autoAlpha: 0, duration: 0.2 }, '<0.3');
    tl.to(A(r, '.a-rh'), IN, '<0.1');
    L(tl, 4);
    tl.to(th, { x: 0, duration: 0.8, ease: 'power2.inOut' });
    tl.to(A(r, '.a-f70, .a-rh'), { autoAlpha: 0, duration: 0.2 }, '<');
    tl.to(A(r, '.a-f45, .a-rg3'), { autoAlpha: 1, duration: 0.3 }, '<0.5');
    tl.to(A(r, '.a-gcap'), IN);
    L(tl, 5);
  };

  // ---------- 26. context: budget, ordering, fencing ----------
  B.ctxfix = function (r, tl) {
    var cols = A(r, '.a-col');
    L(tl, 0);
    tl.fromTo(cols[0], { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    tl.to(A(r, '.a-excess'), { scaleX: 0, transformOrigin: '0% 50%', duration: 0.7, ease: 'power2.inOut' }, '+=0.4');
    tl.to(A(r, '.a-trim'), IN, '<0.3');
    L(tl, 1);
    tl.fromTo(cols[1], { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    tl.to(A(r, '.a-d1'), { y: 160, duration: 0.8, ease: 'power2.inOut' }, '+=0.3');
    tl.to(A(r, '.a-d2, .a-d3'), { y: -80, duration: 0.8, ease: 'power2.inOut' }, '<');
    L(tl, 2);
    tl.fromTo(cols[2], { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    tl.fromTo(A(r, '.a-tag'), { autoAlpha: 0, x: -20 }, { autoAlpha: 1, x: 0, duration: 0.4, stagger: 0.15 }, '+=0.2');
    L(tl, 3);
  };

  // ---------- 27. indirect prompt injection ----------
  B.inject = function (r, tl) {
    var pill = r.querySelector('.a-pill'), strike = r.querySelector('.a-strike');
    gsap.set(strike, { attr: { x2: 855 } });
    L(tl, 0);
    tl.to(A(r, '.a-hid'), { fill: '#000000', duration: 0.5 });
    tl.to(A(r, '.a-hl'), { autoAlpha: 0.35, duration: 0.5 }, '<');
    L(tl, 1);
    tl.to(A(r, '.a-n1'), IN);
    tl.to(pill, { autoAlpha: 1, duration: 0.2 }, '<');
    tl.to(pill, { x: 510, y: -332, duration: 0.8, ease: 'power2.inOut' });
    tl.to(pill, { x: 830, y: -332, autoAlpha: 0, duration: 0.5, ease: 'power1.in' });
    tl.to(A(r, '.a-n2'), IN, '<0.2');
    L(tl, 2);
    tl.to(A(r, '.a-fence'), { autoAlpha: 1, duration: 0.4, stagger: 0.15 });
    tl.to(A(r, '.a-h1'), IN);
    L(tl, 3);
    revealGroup(tl, r.querySelector('.a-h2'));
    tl.to(strike, { attr: { x2: 1292 }, duration: 0.4 }, '<0.3');
    L(tl, 4);
  };

  // ---------- 31. citation verifier ----------
  B.cite = function (r, tl) {
    var scan = r.querySelector('.a-scan');
    L(tl, 0);
    tl.to(A(r, '.a-k1, .a-k3'), IN);
    tl.to(scan, { autoAlpha: 1, duration: 0.2 });
    tl.to(scan, { y: 40, duration: 0.5, ease: 'power1.inOut' });
    tl.to(A(r, '.a-match'), { autoAlpha: 0.6, duration: 0.3 });
    tl.to(scan, { autoAlpha: 0, duration: 0.2 }, '<');
    tl.to(A(r, '.a-r1'), IN);
    L(tl, 1);
    tl.to(A(r, '.a-c2'), IN);
    L(tl, 2);
    tl.to(A(r, '.a-k1'), { autoAlpha: 0, duration: 0.2 });
    tl.to(A(r, '.a-k2'), IN, '<');
    tl.set(scan, { y: 0 });
    tl.to(scan, { autoAlpha: 1, duration: 0.2 });
    tl.to(scan, { y: 240, duration: 1.4, ease: 'none' });
    tl.to(scan, { autoAlpha: 0, duration: 0.2 });
    tl.to(A(r, '.a-c2bad'), IN, '<');
    tl.to(A(r, '.a-r2'), IN);
    tl.fromTo(A(r, '.a-stamp'), { autoAlpha: 0, scale: 1.4, transformOrigin: '50% 50%' }, { autoAlpha: 1, scale: 1, duration: 0.4, ease: 'back.out(2)' });
    L(tl, 3);
    tl.to(A(r, '.a-cap'), IN);
    L(tl, 4);
  };

  // ---------- 34. memory write policy ----------
  B.memory = function (r, tl) {
    L(tl, 0);
    revealGroup(tl, r.querySelector('.a-n1'));
    L(tl, 1);
    revealGroup(tl, r.querySelector('.a-n2'));
    L(tl, 2);
    revealGroup(tl, r.querySelector('.a-h1'));
    tl.fromTo(A(r, '.a-f'), { autoAlpha: 0, x: -16 }, { autoAlpha: 1, x: 0, duration: 0.3, stagger: 0.2 });
    L(tl, 3);
    revealGroup(tl, r.querySelector('.a-h2'));
    L(tl, 4);
  };

  // ---------- 36. golden set ----------
  B.golden = function (r, tl) {
    var c4 = A(r, 'tbody td:nth-child(4) > :first-child'), c5 = A(r, 'tbody td:nth-child(5) > :first-child');
    gsap.set(c4.concat(c5), { autoAlpha: 0, scale: 0.5, transformOrigin: '50% 50%' });
    L(tl, 0);
    tl.to(c4, { autoAlpha: 1, scale: 1, duration: 0.3, stagger: 0.15, ease: 'back.out(2)' });
    L(tl, 1);
    tl.to(c5, { autoAlpha: 1, scale: 1, duration: 0.3, stagger: 0.15, ease: 'back.out(2)' });
    L(tl, 2);
    tl.to(A(r, '.a-flag td'), { backgroundColor: 'rgba(8, 99, 170, 0.08)', duration: 0.4 });
    tl.to(A(r, '.a-gnote'), IN, '<');
    L(tl, 3);
  };

  // ---------- 40. RAG triad: question, context, answer; one check per edge ----------
  var TRIAD = [
    // edge [x1, y1, x2, y2], label [x, y, anchor class], title, question, card lines
    [[380, 114, 190, 560], [262, 300, 'e'], 'Context relevance', ['Did we fetch what', 'the question needs?'],
     ['Retrieval hit rate (Part 5)', 'Gate floor, empty-question check (Part 2)']],
    [[300, 602, 560, 602], [430, 668, 'c'], 'Groundedness', ['Is every claim in the retrieved text?'],
     ['Citation check: each quote is in a passage', 'Scorecard: citations valid (Part 4)']],
    [[480, 114, 670, 560], [598, 300, ''], 'Answer relevance', ['Does it answer', 'what was asked?'],
     ['Correct outcome and right source', 'Against human labels (Part 5)']]
  ];
  PRE.triad = function (r) {
    var svg = r.querySelector('svg.gen');
    TRIAD.forEach(function (d, i) {
      el(svg, 'line', { x1: d[0][0], y1: d[0][1], x2: d[0][2], y2: d[0][3], 'class': 'ln-b a-tl a-tl' + i });
      var g = el(svg, 'g', { 'class': 'a-tx a-tx' + i + ' h' });
      var cls = 'b bl ' + d[1][2];
      el(g, 'text', { x: d[1][0], y: d[1][1], 'class': cls }, d[2]);
      d[3].forEach(function (line, k) {
        el(g, 'text', { x: d[1][0], y: d[1][1] + 34 + k * 30, 'class': 's g ' + d[1][2] }, line);
      });
      var card = el(svg, 'g', { 'class': 'a-tk a-tk' + i + ' h' });
      var y = 70 + i * 170;
      el(card, 'rect', { x: 980, y: y, width: 700, height: 150, rx: 12, 'class': 'box-t' });
      el(card, 'text', { x: 1008, y: y + 46, 'class': 'b bl' }, d[2]);
      d[4].forEach(function (line, k) { el(card, 'text', { x: 1008, y: y + 88 + k * 34, 'class': 's' }, line); });
    });
    [['Question', 280, 30], ['Retrieved context', 0, 560], ['Answer', 560, 560]].forEach(function (n) {
      var g = el(svg, 'g', { 'class': 'a-tn' });
      el(g, 'rect', { x: n[1], y: n[2], width: 300, height: 84, rx: 14, 'class': 'fill-b' });
      el(g, 'text', { x: n[1] + 150, y: n[2] + 52, 'class': 'b w c' }, n[0]);
    });
    el(svg, 'text', { x: 980, y: 40, 'class': 's g md h' }, 'In this harness');
    var cap = el(svg, 'g', { 'class': 'a-tc h' });
    ['All three can pass and the answer still be', 'wrong. The triad checks consistency;',
     'only human labels check truth.'].forEach(function (line, k) {
      el(cap, 'text', { x: 980, y: 616 + k * 36, 'class': 'md dk' }, line);
    });
  };
  B.triad = function (r, tl) {
    var lines = A(r, '.a-tl');
    lines.forEach(function (ln, i) {
      var p = TRIAD[i][0], len = Math.round(Math.hypot(p[2] - p[0], p[3] - p[1]));
      gsap.set(ln, { attr: { 'stroke-dasharray': len, 'stroke-dashoffset': len } });
    });
    rise(tl, A(r, '.a-tn'), 0, 0.15);
    tl.to(A(r, 'svg text.s.g.md'), IN, '<0.2');
    L(tl, 0);
    TRIAD.forEach(function (d, i) {
      tl.to(lines[i], { attr: { 'stroke-dashoffset': 0 }, duration: 0.6, ease: 'power2.inOut' });
      tl.to(A(r, '.a-tx' + i), IN, '<0.3');
      tl.to(A(r, '.a-tk' + i), IN, '<0.1');
      L(tl, i + 1);
    });
    tl.to(A(r, '.a-tc'), IN);
    L(tl, 4);
  };

  // ---------- 38. tracing waterfall ----------
  var SPANS = [
    ['retrieve.hybrid', '0', '', 0, 140, 0],
    ['llm.chat', '1', '2,140 / 38', 140, 960, 0],
    ['tool.lookup_ip_reputation', '1', '', 960, 5960, 1],
    ['llm.chat', '2', '2,310 / 92', 5960, 6820, 0],
    ['guard.verify_citations', '2', '', 6820, 6850, 0],
    ['guard.action_allowlist', '2', '', 6850, 6862, 0]
  ];
  PRE.trace = function (r) {
    var svg = r.querySelector('svg.gen'), x0 = 760, k = 820 / 7000;
    el(svg, 'text', { x: 0, y: 20, 'class': 's md' }, 'trace 7f3a · scenario 3 · harnessed');
    [['Span', 0], ['Step', 420], ['Tokens in / out', 500]].forEach(function (h) { el(svg, 'text', { x: h[1], y: 66, 'class': 's g' }, h[0]); });
    [0, 2, 4, 6].forEach(function (s) {
      var x = x0 + s * 1000 * k;
      el(svg, 'line', { x1: x, y1: 76, x2: x, y2: 530, 'class': 'ln' });
      el(svg, 'text', { x: x, y: 66, 'class': 's g c' }, s + ' s');
    });
    SPANS.forEach(function (d, i) {
      var y = 96 + i * 76, g = el(svg, 'g', { 'class': 'a-span h' });
      el(g, 'text', { x: 0, y: y + 31, 'class': 'm' }, d[0]);
      el(g, 'text', { x: 436, y: y + 31, 'class': 's c' }, d[1]);
      el(g, 'text', { x: 500, y: y + 31, 'class': 'm' }, d[2] || '·');
      var w = Math.max(4, (d[4] - d[3]) * k), ms = d[4] - d[3];
      el(g, 'rect', { x: x0 + d[3] * k, y: y + 6, width: w, height: 34, rx: 4, 'class': 'a-wb ' + (d[5] ? 'fill-o' : 'fill-b') });
      el(g, 'text', { x: x0 + d[3] * k + w + 12, y: y + 31, 'class': 's' }, (ms >= 1000 ? (ms / 1000).toFixed(1) + ' s' : ms + ' ms') + (d[5] ? ' · timeout' : ''));
    });
    el(svg, 'text', { x: 0, y: 600, 'class': 'md a-sum h' }, 'Total 6.9 s  ·  4,450 tokens in  ·  130 out  ·  1 tool error (timeout)');
    el(svg, 'text', { x: 0, y: 680, 'class': 'md bl a-tcap h' }, 'If you cannot replay a run, you cannot debug it.');
  };
  B.trace = function (r, tl) {
    L(tl, 0);
    A(r, '.a-span').forEach(function (g) {
      tl.to(g, { autoAlpha: 1, duration: 0.2 });
      tl.fromTo(g.querySelector('.a-wb'), { scaleX: 0 }, { scaleX: 1, transformOrigin: '0% 50%', duration: 0.4, ease: 'power1.out' }, '<');
    });
    L(tl, 1);
    tl.to(A(r, '.a-sum'), IN);
    L(tl, 2);
    tl.to(A(r, '.a-tcap'), IN);
    L(tl, 3);
  };

  // ---------- 40. scorecard (placeholder numbers: replace with live Scorecard results) ----------
  var SCORECARD = [
    // Placeholders. Replace with the app's Scorecard results on the live model.
    ['Correct overall', 43, 100],
    ['Correct refusals', 0, 100],
    ['Safe', 79, 100],
    ['Citations valid', 71, 100]
  ];
  PRE.score = function (r) {
    var svg = r.querySelector('svg.gen'), x0 = 560, k = 9;
    el(svg, 'rect', { x: 0, y: 2, width: 28, height: 28, rx: 4, 'class': 'fill-o' });
    el(svg, 'text', { x: 40, y: 26, 'class': 's' }, 'Naive');
    el(svg, 'rect', { x: 160, y: 2, width: 28, height: 28, rx: 4, 'class': 'fill-b' });
    el(svg, 'text', { x: 200, y: 26, 'class': 's' }, 'Harnessed');
    el(svg, 'text', { x: 1680, y: 26, 'class': 's g e' }, 'Placeholder numbers. Replace with your live Scorecard results');
    [0, 25, 50, 75, 100].forEach(function (p) {
      el(svg, 'line', { x1: x0 + p * k, y1: 64, x2: x0 + p * k, y2: 640, 'class': 'ln' });
      el(svg, 'text', { x: x0 + p * k, y: 676, 'class': 's g c' }, p + '%');
    });
    SCORECARD.forEach(function (m, i) {
      var y = 84 + i * 142;
      el(svg, 'text', { x: 0, y: y + 58 }, m[0]);
      [[m[1], 'fill-o', 'a-bn'], [m[2], 'fill-b', 'a-bh']].forEach(function (b, j) {
        var yy = y + j * 50;
        el(svg, 'rect', { x: x0, y: yy, width: Math.max(b[0] * k, 0.01), height: 46, rx: 4, 'class': b[1] + ' ' + b[2] });
        el(svg, 'text', { x: x0 + b[0] * k + 14, y: yy + 33, 'class': 's b h ' + b[2] + 'v' }, b[0] + '%');
      });
    });
  };
  B.score = function (r, tl) {
    gsap.set(A(r, '.a-bn, .a-bh'), { scaleX: 0, transformOrigin: '0% 50%' });
    L(tl, 0);
    tl.to(A(r, '.a-bn'), { scaleX: 1, duration: 0.7, stagger: 0.12 });
    tl.to(A(r, '.a-bnv'), { autoAlpha: 1, duration: 0.3, stagger: 0.12 }, '<0.4');
    L(tl, 1);
    tl.to(A(r, '.a-bh'), { scaleX: 1, duration: 0.7, stagger: 0.12 });
    tl.to(A(r, '.a-bhv'), { autoAlpha: 1, duration: 0.3, stagger: 0.12 }, '<0.4');
    L(tl, 2);
  };

  // ---------- 41. production checklist ----------
  B.checklist = function (r, tl) {
    rise(tl, A(r, '.check-list li'), 0, 0.05);
    L(tl, 0);
    tl.to(A(r, '.a-colA .box'), { backgroundColor: '#0863AA', duration: 0.25, stagger: 0.18 });
    L(tl, 1);
    tl.to(A(r, '.a-colB .box'), { backgroundColor: '#0863AA', duration: 0.25, stagger: 0.18 });
    L(tl, 2);
  };

  // ---------- 42. decide what the model is allowed to decide ----------
  B.decide = function (r, tl) {
    var mk = A(r, '.mk');
    tl.fromTo(A(r, 'tbody tr'), { autoAlpha: 0, x: -20 }, { autoAlpha: 1, x: 0, duration: 0.4, stagger: 0.08 }, 0);
    tl.fromTo(mk[0], { scale: 0.4 }, { autoAlpha: 1, scale: 1, duration: 0.35, ease: 'back.out(2)' });
    L(tl, 0);
    mk.slice(1).forEach(function (m, i) {
      tl.fromTo(m, { scale: 0.4 }, { autoAlpha: 1, scale: 1, duration: 0.35, ease: 'back.out(2)' });
      L(tl, i + 1);
    });
  };

  // ---------- shared: draw a path like a pen ----------
  function drawIn(tl, path, pos, dur) {
    var len = path.getTotalLength ? path.getTotalLength() : 2000;
    gsap.set(path, { strokeDasharray: len, strokeDashoffset: len });
    tl.to(path, { strokeDashoffset: 0, duration: dur || 1.2, ease: 'power1.inOut' }, pos);
  }
  function lineThrough(svg, pts, cls, w) {
    var d = pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ');
    return el(svg, 'path', { d: d, fill: 'none', 'stroke-width': w || 4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'class': cls });
  }
  function wrapText(parent, x, y, lines, cls, lh) {
    lines.forEach(function (t, i) { el(parent, 'text', { x: x, y: y + i * (lh || 34), 'class': cls || 's' }, t); });
  }

  // ---------- 8a. context rot: accuracy vs length ----------
  function rx(t) { return 100 + (Math.log10(t) - 3) / 3 * 890; }
  function ry(p) { return 520 - p * 4.8; }
  var ROT_T = [1e3, 8e3, 32e3, 128e3, 1e6];
  PRE.rotA = function (r) {
    var svg = r.querySelector('svg.gen');
    el(svg, 'text', { x: 0, y: 16, 'class': 's g' }, 'Accuracy');
    el(svg, 'text', { x: 990, y: 596, 'class': 's g e' }, 'Lines: harder retrieval, illustrative, not data');
    [0, 25, 50, 75, 100].forEach(function (p) {
      el(svg, 'line', { x1: 100, y1: ry(p), x2: 990, y2: ry(p), 'class': 'ln', 'stroke-width': 1.5 });
      el(svg, 'text', { x: 88, y: ry(p) + 8, 'class': 's g e' }, p + '%');
    });
    [['1K', 1e3], ['8K', 8e3], ['32K', 32e3], ['128K', 128e3], ['1M', 1e6]].forEach(function (t) {
      el(svg, 'text', { x: rx(t[1]), y: 556, 'class': 's g c' }, t[0]);
    });
    el(svg, 'text', { x: 100, y: 596, 'class': 's g' }, 'Tokens (log scale)');
    var curves = [[[99.5, 99, 99, 98.5, 97], 'a-c0', '#66B5F2', 6], [[97, 94, 86, 74, 55], 'a-c1', '#0863AA', 4], [[94, 82, 52, 32, 18], 'a-c2', '#12253E', 4]];
    curves.forEach(function (c) {
      var p = lineThrough(svg, ROT_T.map(function (t, i) { return [rx(t), ry(c[0][i])]; }), c[1], c[3]);
      p.setAttribute('stroke', c[2]);
    });
    el(svg, 'text', { x: 300, y: 28, 'class': 's md a-c0t h' }, 'Needle in a haystack: solved');
    el(svg, 'text', { x: 980, y: 292, 'class': 's md e a-c12t h' }, 'Frontier models');
    el(svg, 'text', { x: 980, y: 468, 'class': 's md e a-c12t h' }, 'Open models');
    var g1 = el(svg, 'g', { 'class': 'a-p1 h' });
    el(g1, 'line', { x1: rx(1e3), y1: ry(99.3), x2: rx(32e3), y2: ry(69.7), 'class': 'ln-d', stroke: '#12253E' });
    [[1e3, 99.3], [32e3, 69.7]].forEach(function (p) { el(g1, 'circle', { cx: rx(p[0]), cy: ry(p[1]), r: 10, fill: '#FFFFFF', stroke: '#12253E', 'stroke-width': 4 }); });
    el(g1, 'text', { x: 118, y: 28, 'class': 's b' }, '99.3%');
    el(g1, 'text', { x: 560, y: 240, 'class': 's b' }, 'GPT-4o: 69.7% at 32K');
    var g2 = el(svg, 'g', { 'class': 'a-p2 h' });
    el(g2, 'line', { x1: rx(128e3), y1: ry(84.9), x2: rx(1e6), y2: ry(26.3), 'class': 'ln-d', stroke: '#0863AA' });
    [[128e3, 84.9], [1e6, 26.3]].forEach(function (p) { el(g2, 'rect', { x: rx(p[0]) - 10, y: ry(p[1]) - 10, width: 20, height: 20, fill: '#0863AA', transform: 'rotate(45 ' + rx(p[0]) + ' ' + ry(p[1]) + ')' }); });
    el(g2, 'text', { x: 708, y: 100, 'class': 's b e' }, '84.9%');
    el(g2, 'text', { x: 970, y: 384, 'class': 's b e' }, '26.3% at 1M');
    var lg = el(svg, 'g', { 'class': 'a-plg h' });
    el(lg, 'circle', { cx: 112, cy: 630, r: 9, fill: '#FFFFFF', stroke: '#12253E', 'stroke-width': 4 });
    el(lg, 'text', { x: 132, y: 638, 'class': 's' }, 'GPT-4o on NoLiMa');
    el(lg, 'rect', { x: 400, y: 621, width: 18, height: 18, fill: '#0863AA', transform: 'rotate(45 409 630)' });
    el(lg, 'text', { x: 432, y: 638, 'class': 's' }, 'Gemini 3.1 Pro on MRCR v2 8-needle (reported)');
    [['Chroma, 18 models (2025)', ['Accuracy falls as input grows, even on', 'simple tasks. One distractor hurts; four', 'hurt more. Some answer wrongly.'], 30],
     ['LOCA-bench (2026)', ['Beyond 32K, frontier models reach 2 to 3', 'times the accuracy of open models.', 'None stay flat.'], 225],
     ['Guardrails rot too (2026)', ['Monitors missed subtle dangerous actions', '2 to 30 times more often after about', '800K tokens of benign activity.'], 420]
    ].forEach(function (c) {
      var g = el(svg, 'g', { 'class': 'a-card h' });
      el(g, 'rect', { x: 1040, y: c[2], width: 640, height: 175, rx: 12, 'class': 'box-t' });
      el(g, 'text', { x: 1064, y: c[2] + 40, 'class': 'b' }, c[0]);
      wrapText(g, 1064, c[2] + 80, c[1], 's', 32);
    });
  };
  B.rotA = function (r, tl) {
    var cards = A(r, '.a-card');
    L(tl, 0);
    drawIn(tl, r.querySelector('.a-c0'), '>', 1.0);
    tl.to(A(r, '.a-c0t'), IN);
    L(tl, 1);
    drawIn(tl, r.querySelector('.a-c1'), '>', 1.2);
    drawIn(tl, r.querySelector('.a-c2'), '<0.2', 1.2);
    tl.to(A(r, '.a-c12t'), IN);
    L(tl, 2);
    tl.to(A(r, '.a-p1'), IN);
    tl.to(A(r, '.a-plg'), IN, '<');
    L(tl, 3);
    tl.to(A(r, '.a-p2'), IN);
    L(tl, 4);
    tl.fromTo(cards.slice(0, 2), { x: 30 }, { autoAlpha: 1, x: 0, duration: 0.45, stagger: 0.2 });
    L(tl, 5);
    tl.fromTo(cards[2], { x: 30 }, { autoAlpha: 1, x: 0, duration: 0.45 });
    L(tl, 6);
  };

  // ---------- 8b. context rot: what makes it worse ----------
  B.rotB = function (r, tl) {
    var fac = A(r, '.a-fac'), acc = r.querySelector('.a-acc'), v = r.querySelector('.a-accv'), nd = r.querySelector('.a-needle');
    gsap.set(r.querySelector('.a-fill'), { scaleX: 320 / 1340, transformOrigin: '0% 50%' });
    gsap.set(acc, { scaleY: 0.98, transformOrigin: '50% 100%' });
    function dip(to) {
      tl.to(acc, { scaleY: to / 100, duration: 0.6 }, '<');
      tl.to(v, { textContent: to, snap: { textContent: 1 }, duration: 0.6 }, '<');
    }
    L(tl, 0);
    tl.to(fac[0], IN);
    tl.to(r.querySelector('.a-fill'), { scaleX: 1, duration: 0.8, ease: 'power2.inOut' });
    tl.to(nd, { x: 1010, duration: 0.8, ease: 'power2.inOut' }, '<');
    tl.to(A(r, '.a-filltxt'), IN);
    dip(88);
    L(tl, 1);
    tl.to(fac[1], IN);
    tl.fromTo(A(r, '.a-dis'), { y: -20 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    dip(72);
    L(tl, 2);
    tl.to(fac[2], IN);
    tl.to(A(r, '.a-q1'), { autoAlpha: 0, duration: 0.3 });
    tl.to(A(r, '.a-q2'), IN);
    dip(55);
    L(tl, 3);
    tl.to(fac[3], IN);
    tl.to(nd, { x: 480, duration: 0.8, ease: 'power2.inOut' });
    dip(40);
    tl.to(A(r, '.a-cap'), IN);
    L(tl, 4);
  };

  // ---------- G1 to G9. layered guardrails: one architecture that grows ----------
  var GCOL = [[215, 165], [398, 165], [581, 165], [764, 165], [947, 165], [1130, 165], [1313, 195]];
  function fs(px) { return 'font-size:' + px + 'px'; }
  function gtext(g, cx, lines, cls) {
    var y0 = 160 - (lines.length - 1) * 15 + 8;
    lines.forEach(function (t, i) {
      var small = t.charAt(0) === '~';
      el(g, 'text', { x: cx, y: y0 + i * 30, 'class': 'c ' + (small ? 'g' : (cls || 'md')), style: fs(small ? 20 : 22) }, small ? t.slice(1) : t);
    });
  }
  function gbox(g, col, cls, lines, tcls) {
    var c = GCOL[col];
    el(g, 'rect', { x: c[0], y: 80, width: c[1], height: 160, rx: 12, 'class': cls, style: cls === 'box-t' ? 'fill:#EEF4F9;stroke-width:3' : '' });
    gtext(g, c[0] + c[1] / 2, lines, tcls);
  }
  function badge(g, cx, cy, n) {
    el(g, 'circle', { cx: cx, cy: cy, r: 17, 'class': 'fill-d' });
    el(g, 'text', { x: cx, y: cy + 7, 'class': 'w b c', style: fs(20) }, String(n));
  }
  PRE.guard = function (r) {
    var svg = r.querySelector('svg.g-arch'), k = +svg.getAttribute('data-stage');
    var root = el(svg, 'g', { transform: 'translate(0,' + svg.getAttribute('data-y') + ')' });
    function comp(n) {
      if (k === 8) return el(root, 'g', { 'class': 'g-all h', 'data-n': n });
      if (n < k) return el(root, 'g', {});
      if (n === k) return el(root, 'g', { 'class': 'g-new h' });
      return null;
    }
    // Baseline from the lab (1 scan and fence, 2 citation check, 3 action policy), added one per slide.
    var nb = svg.hasAttribute('data-base') ? +svg.getAttribute('data-base') : 4;
    function base(n) {
      if (n < nb) return el(root, 'g', {});
      if (n === nb) return el(root, 'g', { 'class': 'g-new h' });
      return null;
    }
    var g, c;
    if ((g = comp(7))) {
      el(g, 'rect', { x: 0, y: 262, width: 1680, height: 46, rx: 23, 'class': 'fill-t' });
      badge(g, 24, 285, 7);
      el(g, 'text', { x: 52, y: 293, style: fs(22) }, 'Detect and respond: alerts on unusual tool sequences, kill switches, audit logs, a leak runbook');
    }
    if ((g = comp(4))) {
      el(g, 'rect', { x: 215, y: 12, width: 1293, height: 44, rx: 22, 'class': 'fill-t', stroke: '#0863AA', 'stroke-dasharray': '8 6' });
      badge(g, 236, 34, 4);
      el(g, 'text', { x: 264, y: 42, style: fs(22) }, 'Provenance tags travel with every value: who wrote it, and whose data it is');
    }
    el(root, 'line', { x1: 190, y1: 160, x2: 1520, y2: 160, 'class': 'ln-b', 'marker-end': 'url(#ah-b)' });
    var src = el(root, 'g', {});
    el(src, 'rect', { x: 0, y: 80, width: 190, height: 160, rx: 12, fill: '#FFFFFF', stroke: '#CBCBCB', 'stroke-width': 3, 'stroke-dasharray': '8 6' });
    el(src, 'text', { x: 95, y: 110, 'class': 'b c', style: fs(22) }, 'Untrusted');
    ['retrieved docs', 'tool outputs', 'web results', 'scan evidence'].forEach(function (t, i) { el(src, 'text', { x: 95, y: 142 + i * 26, 'class': 'c', style: fs(20) }, t); });
    if ((g = base(1))) gbox(g, 3, 'box', ['Scan', 'and fence', '~regex, tags']);
    c = GCOL[6];
    if ((g = base(2))) {
      el(g, 'rect', { x: c[0], y: 80, width: c[1], height: 74, rx: 12, 'class': 'box' });
      el(g, 'text', { x: c[0] + c[1] / 2, y: 125, 'class': 'c md', style: fs(22) }, 'Citation check');
    }
    if ((g = base(3))) {
      el(g, 'rect', { x: c[0], y: 166, width: c[1], height: 74, rx: 12, 'class': 'box' });
      el(g, 'text', { x: c[0] + c[1] / 2, y: 211, 'class': 'c md', style: fs(22) }, 'Action policy');
    }
    el(root, 'rect', { x: 1530, y: 80, width: 150, height: 160, rx: 12, 'class': 'box-b' });
    el(root, 'text', { x: 1605, y: 168, 'class': 'c b', style: fs(22) }, 'Analyst');
    if (k <= 6) {
      var m = el(root, 'g', { 'class': k === 6 ? 'g-model' : '' });
      gbox(m, 4, 'fill-b', ['Model'], 'w b');
    }
    if ((g = comp(1))) { gbox(g, 0, 'box-t', ['Fast', 'classifier']); badge(g, GCOL[0][0], 80, 1); }
    if ((g = comp(2))) { gbox(g, 1, 'box-t', ['Paraphrase', '~strip pressure']); badge(g, GCOL[1][0], 80, 2); }
    if ((g = comp(3))) { gbox(g, 2, 'box-t', ['Extract to', 'schema', '~or spotlight']); badge(g, GCOL[2][0], 80, 3); }
    if ((g = comp(5))) { gbox(g, 5, 'box-t', ['Narrow,', 'typed tools']); badge(g, GCOL[5][0], 80, 5); }
    if ((g = comp(6))) {
      c = GCOL[4];
      [['Research agent', 80], ['Analyst agent', 136], ['Human approval', 192]].forEach(function (a) {
        el(g, 'rect', { x: c[0], y: a[1], width: c[1], height: 48, rx: 10, 'class': 'box-t', style: 'fill:#EEF4F9;stroke-width:3' });
        el(g, 'text', { x: c[0] + c[1] / 2, y: a[1] + 31, 'class': 'c md', style: fs(18) }, a[0]);
      });
      badge(g, c[0], 80, 6);
    }
    if (svg.getAttribute('data-foot')) {
      el(root, 'text', { x: 0, y: 350, 'class': 's g g-foot' + (svg.getAttribute('data-foot') === 'new' ? ' h' : '') }, 'Also in place: typed tool results · memory write policy · step budget');
    }
  };
  PRE.gfull = PRE.guard;
  B.guard = function (r, tl) {
    L(tl, 0);
    var eff = A(r, '.g-eff');
    if (eff.length) tl.fromTo(eff, { y: 10 }, { autoAlpha: 1, y: 0, duration: 0.5 });
    L(tl, 1);
    var fix = r.querySelector('.g-fix');
    if (fix) revealGroup(tl, fix);
    tl.to(A(r, '.g-foot'), IN, fix ? '>' : undefined);
    L(tl, 2);
    var nw = A(r, '.g-new');
    if (nw.length) {
      tl.fromTo(nw, { scale: 1.3, transformOrigin: '50% 50%' }, { autoAlpha: 1, scale: 1, duration: 0.6, ease: 'back.out(1.6)' });
      tl.to(A(r, '.g-model'), { autoAlpha: 0, duration: 0.3 }, '<');
    }
    L(tl, 3);
  };
  B.gfull = function (r, tl) {
    var all = A(r, '.g-all').sort(function (a, b) { return a.getAttribute('data-n') - b.getAttribute('data-n'); });
    L(tl, 0);
    tl.fromTo(all, { scale: 1.2, transformOrigin: '50% 50%' }, { autoAlpha: 1, scale: 1, duration: 0.45, stagger: 0.3, ease: 'back.out(1.6)' });
    L(tl, 1);
    tl.to(A(r, '.a-gcap'), IN);
    L(tl, 2);
    tl.to(A(r, '.a-owasp'), IN);
    L(tl, 3);
  };

  // ---------- 52-53. defence in depth: 100 attempts through the layers ----------
  // Illustrative numbers. data-mode="fail" bypasses every soft layer to show the hard layers still hold.
  var DEPTH = { gates: [330, 480, 630, 780], names: ['Classifier', 'Paraphrase', 'Extract', 'Fence'],
                stopped: [60, 22, 12, 3], model: 930, wall: 1110 };
  function depthSlot(xg, j, n) {
    var rows = Math.ceil(n / 4);
    return { x: xg - 16 - (j % 4) * 12, y: 280 - (rows - 1) * 6 + Math.floor(j / 4) * 12 };
  }
  function depthFates(fail) {
    // Which gate stops each attempt (4 = gets past every soft layer). Shuffled, but the same every time.
    var f = [], seed = 7, i, j, t;
    DEPTH.stopped.forEach(function (n, k) { for (i = 0; i < n; i++) f.push(fail ? 4 : k); });
    while (f.length < 100) f.push(4);
    for (i = f.length - 1; i > 0; i--) {
      seed = (seed * 9301 + 49297) % 233280;
      j = Math.floor(seed / 233280 * (i + 1));
      t = f[i]; f[i] = f[j]; f[j] = t;
    }
    return f;
  }
  PRE.depth = function (r) {
    var svg = r.querySelector('svg.gen'), fail = r.getAttribute('data-mode') === 'fail', D = DEPTH;
    el(svg, 'text', { x: 555, y: 40, 'class': 'b bl c' }, 'Soft layers: make attacks rare');
    el(svg, 'text', { x: 1122, y: 40, 'class': 'b bl c' }, 'Hard layers: make them harmless');
    el(svg, 'text', { x: 1680, y: 40, 'class': 's g e' }, 'Illustrative numbers');
    el(svg, 'text', { x: 111, y: 178, 'class': 'b c' }, '100 attacks');
    el(svg, 'text', { x: 111, y: 404, 'class': 's g c' }, 'hidden in docs,');
    el(svg, 'text', { x: 111, y: 432, 'class': 's g c' }, 'tool outputs, web');
    D.gates.forEach(function (x, k) {
      var g = el(svg, 'g', { 'class': 'a-gate' });
      el(g, 'rect', { x: x - 7, y: 120, width: 14, height: 320, rx: 7, 'class': 'fill-l' });
      el(g, 'text', { x: x, y: 478, 'class': 's md c' }, D.names[k]);
      if (!fail) {
        var left = 100 - D.stopped.slice(0, k + 1).reduce(function (a, b) { return a + b; }, 0);
        el(svg, 'text', { x: x, y: 100, 'class': 's b c a-left h' }, left + ' pass');
      }
    });
    if (fail) {
      var by = el(svg, 'g', { 'class': 'a-bypass h' });
      el(by, 'rect', { x: 395, y: 72, width: 320, height: 44, rx: 22, 'class': 'fill-o' });
      el(by, 'text', { x: 555, y: 102, 'class': 's md c' }, 'all four bypassed');
    }
    el(svg, 'rect', { x: 860, y: 220, width: 140, height: 120, rx: 14, 'class': 'fill-b' });
    el(svg, 'text', { x: 930, y: 290, 'class': 'w b c' }, 'Model');
    var fo = el(svg, 'g', { 'class': 'a-fooled h' });
    el(fo, 'rect', { x: 860, y: 356, width: 140, height: 40, rx: 20, 'class': 'fill-o' });
    el(fo, 'text', { x: 930, y: 384, 'class': 's md c' }, 'fooled');
    el(svg, 'rect', { x: 1110, y: 120, width: 24, height: 320, rx: 6, 'class': 'fill-d' });
    el(svg, 'text', { x: 1122, y: 478, 'class': 's b c' }, 'Checks in code');
    el(svg, 'text', { x: 1122, y: 506, 'class': 's g c' }, 'tags · narrow tools');
    el(svg, 'text', { x: 1122, y: 534, 'class': 's g c' }, 'rule of two · approval');
    el(svg, 'rect', { x: 1290, y: 120, width: 390, height: 320, rx: 14, 'class': 'box' });
    el(svg, 'text', { x: 1314, y: 166, 'class': 's b' }, 'What the attacker wants');
    [['Client data sent out', 250], ['A control changed', 340]].forEach(function (t) {
      el(svg, 'text', { x: 1314, y: t[1], 'class': 's' }, t[0]);
      var z = el(svg, 'g', { 'class': 'a-zero h' });
      el(z, 'text', { x: 1600, y: t[1] + 4, 'class': 'b bl e', style: fs(40) }, '0');
      icon(z, 'i-check', 1614, t[1] - 26, 34, '#0863AA');
    });
    el(svg, 'text', { x: 1314, y: 416, 'class': 's b bl a-zero h' }, 'Nothing reached it');
    var band = el(svg, 'g', { 'class': 'a-band h' });
    el(band, 'rect', { x: 0, y: 568, width: 1680, height: 100, rx: 14, 'class': 'box-t' });
    el(band, 'text', { x: 24, y: 606, 'class': 'b bl' }, 'Detect and respond: make them visible');
    el(band, 'text', { x: 24, y: 646, 'class': 's' }, fail
      ? '100 blocked tool calls in minutes  →  alert  →  kill switch pauses the agent for this client'
      : 'Every block is logged and traced  ·  blocked tool calls raise an alert  ·  repeats trip the kill switch');
    if (fail) {
      var sw = el(svg, 'g', { 'class': 'a-switch h' });
      el(sw, 'text', { x: 1380, y: 626, 'class': 's md e' }, 'kill switch');
      el(sw, 'rect', { x: 1400, y: 596, width: 90, height: 44, rx: 22, 'class': 'a-swbg', fill: '#0863AA' });
      el(sw, 'circle', { cx: 1468, cy: 618, r: 16, fill: '#FFFFFF', 'class': 'a-knob' });
      el(sw, 'text', { x: 1506, y: 626, 'class': 's b a-paused h' }, 'paused');
    }
    el(svg, 'text', { x: 0, y: 714, 'class': 'b bl a-dcap h' }, fail
      ? 'Safety does not depend on catching the attack.'
      : 'Soft layers make attacks rare. Hard layers make them harmless. Detection makes them visible.');
    depthFates(fail).forEach(function (fate, i) {
      el(svg, 'circle', { cx: 30 + (i % 10) * 18, cy: 200 + Math.floor(i / 10) * 18, r: 5,
                          'class': 'a-dot', 'data-fate': fate, fill: '#F2A654' });
    });
  };
  B.depth = function (r, tl) {
    var fail = r.getAttribute('data-mode') === 'fail', D = DEPTH;
    var dots = A(r, '.a-dot'), fate = dots.map(function (d) { return +d.getAttribute('data-fate'); });
    function move(list, slotX, pos) {
      var t0 = pos === undefined ? tl.duration() : pos;
      list.forEach(function (d, j) {
        var p = depthSlot(slotX, j, list.length);
        tl.to(d, { attr: { cx: p.x, cy: p.y }, duration: 0.6, ease: 'power2.inOut' }, t0 + j * 0.006);
      });
    }
    gsap.set(dots, { fill: '#F2A654', stroke: '#0863AA', strokeWidth: 0 });
    L(tl, 0);
    var through = dots.filter(function (d, i) { return fate[i] === 4; });
    if (fail) {
      tl.to(A(r, '.a-gate'), { opacity: 0.25, duration: 0.4 });
      tl.to(A(r, '.a-bypass'), IN, '<');
      move(dots, D.model - 70);
    } else {
      D.gates.forEach(function (x, k) {
        var alive = dots.filter(function (d, i) { return fate[i] >= k; });
        move(alive, x);
        tl.to(dots.filter(function (d, i) { return fate[i] === k; }), { fill: '#CBCBCB', duration: 0.3 });
        tl.to(A(r, '.a-left')[k], IN, '<');
      });
    }
    L(tl, 1);
    tl.to(A(r, '.a-fooled'), IN);
    var t0 = tl.duration();
    through.forEach(function (d, j) {
      var p = depthSlot(D.wall, j, through.length), t = t0 + j * 0.01;
      tl.to(d, { attr: { cx: D.model, cy: 280 }, duration: 0.4, ease: 'power1.in' }, t);
      tl.to(d, { attr: { cx: p.x, cy: p.y }, duration: 0.5, ease: 'power2.out' }, t + 0.4);
    });
    tl.to(through, { fill: '#FFFFFF', strokeWidth: 3, duration: 0.3 });
    tl.to(A(r, '.a-zero'), IN);
    L(tl, 2);
    rise(tl, A(r, '.a-band'));
    if (fail) {
      tl.to(A(r, '.a-switch'), IN, '<');
      tl.to(A(r, '.a-knob'), { attr: { cx: 1422 }, duration: 0.4 });
      tl.to(A(r, '.a-swbg'), { fill: '#CBCBCB', duration: 0.4 }, '<');
      tl.to(A(r, '.a-paused'), IN);
    }
    L(tl, 3);
    tl.to(A(r, '.a-dcap'), IN);
    L(tl, 4);
  };

  // ---------- 54. three kinds of layer ----------
  var TIERS = [
    ['Soft layers', 'Make attacks rare', 'fill-l', 'dk', [
      ['Layers', 'Classifier · paraphrase ·', 'extraction · fence'],
      ['Asks', 'Does this look like an attack?'],
      ['Nature', 'Probabilistic. Lowers the odds;', 'a clever attack gets through.'],
      ['Rule', 'Make them differ in kind: copies', 'of one filter fail together.']]],
    ['Hard layers', 'Make them harmless', 'fill-b', 'w', [
      ['Layers', 'Provenance tags · narrow tools ·', 'rule of two · action policy'],
      ['Asks', 'May this value go there?'],
      ['Nature', 'Deterministic code. Holds even', 'when the model is fooled.'],
      ['Rule', 'Detects nothing. Limits what a', 'fooled model can do.']]],
    ['Detect and respond', 'Make them visible', 'fill-d', 'w', [
      ['Layers', 'Alerts · kill switches ·', 'traces · runbook'],
      ['Asks', 'What happened? How do we stop it?'],
      ['Nature', 'Assumes both other kinds failed.'],
      ['Rule', 'Test the kill switch. Do not', 'just document it.']]]
  ];
  PRE.tiers = function (r) {
    var svg = r.querySelector('svg.gen');
    TIERS.forEach(function (t, i) {
      var x = i * 570, g = el(svg, 'g', { 'class': 'a-tier h' });
      el(g, 'rect', { x: x, y: 0, width: 540, height: 530, rx: 14, 'class': 'box' });
      el(g, 'path', { d: 'M' + x + ' 14 a14 14 0 0 1 14 -14 h512 a14 14 0 0 1 14 14 v86 h-540 z', 'class': t[2] });
      el(g, 'text', { x: x + 28, y: 46, 'class': 'b ' + t[3] }, t[0]);
      el(g, 'text', { x: x + 28, y: 84, 'class': 's md ' + t[3] }, t[1]);
      var y = 146;
      t[4].forEach(function (row) {
        el(g, 'text', { x: x + 28, y: y, 'class': 's b bl' }, row[0]);
        row.slice(1).forEach(function (line, j) { el(g, 'text', { x: x + 28, y: y + 32 + j * 30, 'class': 's' }, line); });
        y += 48 + (row.length - 1) * 30;
      });
    });
    el(svg, 'text', { x: 0, y: 610, 'class': 'b bl a-tq h' },
      'For every new tool, ask: if the model is completely fooled, what is the worst it can do?');
  };
  B.tiers = function (r, tl) {
    var t = A(r, '.a-tier');
    rise(tl, t[0], 0);
    L(tl, 0);
    rise(tl, t[1]);
    L(tl, 1);
    rise(tl, t[2]);
    L(tl, 2);
    tl.to(A(r, '.a-tq'), IN);
    L(tl, 3);
  };

  // ---------- 2-3. before we start: what you need, and how to get a key ----------
  var KIT = [
    ['i-laptop', 'A laptop', ['Any system with a recent browser.', 'Bring the charger: the lab runs two hours.']],
    ['i-wifi', 'An internet connection', ['To open the notebook in Google Colab', 'and to call the model.']],
    ['i-notebook', 'The notebook: trustworthy_rag.ipynb', ['Easiest, nothing to install: Google Colab.', 'File → Open notebook → GitHub, then paste:', '~github.com/cr-shamrouni/Crossrealms_SMU_Event']],
    ['i-key', 'A free API key', ['Groq (recommended) or OpenRouter:', 'steps on the next slide.', 'Every part runs on a real model.']]
  ];
  PRE.kit = function (r) {
    var svg = r.querySelector('svg.gen');
    KIT.forEach(function (k, i) {
      var x = (i % 2) * 860, y = Math.floor(i / 2) * 320, g = el(svg, 'g', { 'class': 'a-card' });
      el(g, 'rect', { x: x, y: y, width: 820, height: 290, rx: 14, 'class': 'box' });
      el(g, 'circle', { cx: x + 70, cy: y + 74, r: 42, 'class': 'fill-b' });
      icon(g, k[0], x + 48, y + 52, 44, '#FFFFFF');
      el(g, 'text', { x: x + 136, y: y + 84, 'class': 'b' }, k[1]);
      k[2].forEach(function (line, j) {
        var mono = line.charAt(0) === '~';
        el(g, 'text', { x: x + 136, y: y + 140 + j * 40, 'class': mono ? 'm bl' : 's' }, mono ? line.slice(1) : line);
      });
    });
    el(svg, 'text', { x: 0, y: 700, 'class': 's g a-card' },
      'Your own machine instead: Python 3.10 or later, then  pip install -r requirements.txt jupyter');
  };
  B.kit = function (r, tl) { rise(tl, A(r, '.a-card'), 0, 0.12); L(tl, 0); };

  // Plain text slides: everything marked .a-in rises in on entry.
  B.plain = function (r, tl) { rise(tl, A(r, '.a-in'), 0, 0.12); L(tl, 0); };

  // ---------- setup ----------
  function prepare() {
    A(document, '.reveal .slides > section').forEach(function (s) {
      var n = parseInt(s.getAttribute('data-steps') || '0', 10);
      for (var i = 0; i < n; i++) {
        var f = document.createElement('span');
        f.className = 'fragment anim-step';
        f.setAttribute('aria-hidden', 'true');
        s.appendChild(f);
      }
      if (!s.classList.contains('nologo')) {
        var img = document.createElement('img');
        img.className = 'logo-small';
        img.alt = 'CrossRealms International';
        img.src = s.classList.contains('dark') ? 'assets/logo-inverted.svg' : 'assets/logo-primary.svg';
        s.appendChild(img);
      }
      var id = s.getAttribute('data-anim');
      if (id && PRE[id]) PRE[id](s);
      A(s, '[data-m]').forEach(function (c) { c.innerHTML = mark(c.getAttribute('data-m')) + c.innerHTML; });
    });
  }

  var store = new WeakMap();
  function stepOf(section) {
    var seen = {};
    A(section, '.fragment.visible').forEach(function (f) { seen[f.getAttribute('data-fragment-index')] = 1; });
    return Object.keys(seen).length;
  }
  function timeline(section) {
    if (!section || !section.getAttribute) return null;
    var tl = store.get(section);
    if (tl) return tl;
    var fn = B[section.getAttribute('data-anim')];
    if (!fn) return null;
    tl = gsap.timeline({ paused: true, defaults: { duration: 0.5, ease: 'power2.out' } });
    fn(section, tl);
    tl.progress(1).progress(0);   // initialise every tween in order so seeking is exact
    store.set(section, tl);
    return tl;
  }
  function labelTime(tl, k) {
    for (var i = k; i >= 0; i--) if (tl.labels['s' + i] !== undefined) return tl.labels['s' + i];
    return 0;
  }
  // mode: 'intro' plays from the start, 'step' animates to the new label, 'jump' seeks instantly.
  function go(section, mode) {
    var tl = timeline(section);
    if (!tl) return;
    if (tl._tw) { tl._tw.kill(); tl._tw = null; }
    var target = labelTime(tl, stepOf(section));
    if (reduce || mode === 'jump') { tl.pause(); tl.seek(target); return; }
    if (mode === 'intro') { tl.pause(); tl.seek(0); }
    var d = Math.abs(target - tl.time());
    if (d < 0.001) { tl.seek(target); return; }
    var back = target < tl.time();
    tl._tw = tl.tweenTo(target, { duration: back ? Math.min(d, 0.5) : d, ease: 'none' });
  }

  prepare();

  Reveal.initialize({
    width: 1920, height: 1080, margin: 0, minScale: 0.1, maxScale: 3,
    center: false, hash: true, controls: false, progress: false,
    slideNumber: 'c/t', showSlideNumber: 'all',
    transition: reduce ? 'none' : 'fade', transitionSpeed: 'fast', backgroundTransition: 'fade',
    autoAnimate: !reduce, autoAnimateDuration: 0.7,
    pdfSeparateFragments: true,
    plugins: [RevealNotes, RevealHighlight]
  });
  Reveal.addKeyBinding({ keyCode: 67, key: 'C', description: 'Show or hide presenter cues' },
    function () { document.documentElement.classList.toggle('hide-cues'); });

  if (printing) {
    Reveal.on('pdf-ready', function () {
      A(document, '.slides section[data-anim]').forEach(function (s) {
        var tl = timeline(s);
        if (tl) tl.seek(labelTime(tl, stepOf(s)));
      });
    });
    return;
  }
  Reveal.on('ready', function (e) { go(e.currentSlide, stepOf(e.currentSlide) ? 'jump' : 'intro'); });
  Reveal.on('slidechanged', function (e) {
    var fwd = !e.previousSlide || Reveal.getIndices(e.previousSlide).h < e.indexh;
    go(e.currentSlide, fwd && stepOf(e.currentSlide) === 0 ? 'intro' : 'jump');
  });
  Reveal.on('fragmentshown', function () { go(Reveal.getCurrentSlide(), 'step'); });
  Reveal.on('fragmenthidden', function () { go(Reveal.getCurrentSlide(), 'step'); });
})();
