/* 《1위인데, 못 봅니다》 — app.js
   - 모든 페이지: 객석 불(라이트/다크) · 6곳 표심 히트맵(열/행 눌러 보기·불일치 순) · 질문별 1위 역전 보드
   - 홈: 내 OTT 선택(localStorage) · 상태/분야/범위 필터 · 전광판 집계 · 서랍
         내 성적표 PNG 저장(캔버스 1080×1350) + 문구 복사 · OTT 한계가치 계산기("1개 더 구독하면") */
(function () {
  'use strict';

  var THEME_KEY = 'gr-ott:theme';
  var OTT_KEY = 'gr-ott:otts';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var store = {
    get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ── 객석 불 (테마) — 기본은 종이 지면(라이트), 다크는 심야 상영관 ── */
  function applyTheme(t) {
    if (t === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    var btn = $('#themeToggle');
    if (btn) {
      var light = t !== 'dark';
      btn.setAttribute('aria-pressed', light ? 'true' : 'false');
      btn.textContent = light ? '객석 불 끄기' : '객석 불 켜기';
    }
  }
  function initTheme() {
    var saved = store.get(THEME_KEY);
    applyTheme(saved === 'dark' ? 'dark' : 'light');
    var btn = $('#themeToggle');
    if (btn) btn.addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      store.set(THEME_KEY, next);
      applyTheme(next);
    });
  }

  /* ── 링크 복사(작품 페이지 공유 버튼) ── */
  function copyPlain(text, cb) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { cb(true); }, function () { cb(fallbackCopyPlain(text)); });
    } else cb(fallbackCopyPlain(text));
  }
  function fallbackCopyPlain(t) {
    var ta = document.createElement('textarea');
    ta.value = t; ta.setAttribute('readonly', '');
    ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }
  function initCopyUrl() {
    document.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('[data-copy-url]') : null;
      if (!btn) return;
      var url = window.location.href.split('#')[0];
      var st = $('#copyStatus');
      copyPlain(url, function (ok) {
        if (st) st.textContent = ok ? '이 페이지 링크를 복사했습니다 — ' + url : '복사가 막혔습니다. 주소창의 링크를 직접 복사해 주세요.';
      });
    });
  }

  var SVG_PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 1l9 5-9 5z"/></svg>';

  /* ── 6곳 표심 히트맵 (홈·카테고리 페이지 공통, DOM만으로 동작) ── */
  function initHeat() {
    $$('[data-heat]').forEach(function (root) {
      var table = $('table', root), tbody = $('tbody', root);
      if (!table || !tbody) return;
      var detail = $('.heat__detail', root);
      var defaultDetail = detail ? detail.innerHTML : '';
      function flashDetail() {
        if (!detail) return;
        detail.classList.remove('is-new');
        void detail.offsetWidth;
        detail.classList.add('is-new');
      }
      var colButtons = $$('.heat__col', root);
      var sortButtons = $$('[data-heat-sort]', root);
      var names = colButtons.map(function (b) {
        var dn = b.getAttribute('data-name');
        if (dn) return dn;
        var s = $('.heat__short', b) || b;
        return s.textContent.trim();
      });
      var active = null;

      function rowData() {
        return $$('tbody tr', tbody).map(function (tr) {
          var tds = $$('td[data-c]', tr);
          var nameEl = $('.heat__row', tr);
          return {
            tr: tr,
            idx: parseInt(tr.getAttribute('data-heat-row'), 10),
            name: (nameEl || tr.querySelector('th')).textContent.trim(),
            counts: tds.map(function (td) { return parseInt(td.textContent, 10) || 0; })
          };
        });
      }
      function clearHi() {
        $$('.col-hi', tbody).forEach(function (el) { el.classList.remove('col-hi'); });
        $$('tr.row-hi', tbody).forEach(function (tr) { tr.classList.remove('row-hi'); });
        $$('.heat__col, .heat__row', root).forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
      }
      function reset() {
        active = null;
        clearHi();
        if (detail) { detail.innerHTML = defaultDetail; flashDetail(); }
      }
      function showCol(i) {
        var data = rowData();
        data.forEach(function (r) {
          var td = $$('td[data-c]', r.tr)[i];
          if (td) td.classList.add('col-hi');
        });
        var total = 0, top = '', topc = -1, zeros = [];
        data.forEach(function (r) {
          var c = r.counts[i];
          total += c;
          if (c > topc) { topc = c; top = r.name; }
          if (c === 0) zeros.push(r.name);
        });
        var first = data[0];
        var html = '<b>' + esc(names[i]) + '</b> — 이 ' + data.length + '편에서 합쳐 ' + total + '회 언급';
        html += zeros.length
          ? ' · 한 번도 부르지 않은 작품 ' + zeros.length + '편(' + esc(zeros.join(' · ')) + ')'
          : ' · ' + data.length + '편 모두에서 언급';
        html += ' · 가장 많이 부른 작품 「' + esc(top) + '」 ' + topc + '회';
        if (first) html += ' · 종합 1위 「' + esc(first.name) + '」는 ' + first.counts[i] + '회';
        if (detail) { detail.innerHTML = html; flashDetail(); }
      }
      function showRow(idx) {
        var data = rowData();
        var r = data.filter(function (d) { return d.idx === idx; })[0];
        if (!r) return;
        r.tr.classList.add('row-hi');
        var max = -1, min = 999, maxN = [], minN = [], mentioned = 0;
        r.counts.forEach(function (c, ci) {
          if (c > 0) mentioned++;
          if (c > max) { max = c; maxN = [names[ci]]; } else if (c === max) { maxN.push(names[ci]); }
          if (c < min) { min = c; minN = [names[ci]]; } else if (c === min) { minN.push(names[ci]); }
        });
        var html = '<b>「' + esc(r.name) + '」</b> — 6곳 중 ' + mentioned + '곳이 언급';
        html += ' · 가장 많이 부른 곳 ' + esc(maxN.join(' · ')) + ' ' + max + '회';
        html += ' · ' + (min === 0 ? '한 번도 안 부른 곳 ' : '가장 적게 부른 곳 ') + esc(minN.join(' · ')) + ' ' + min + '회';
        if (detail) { detail.innerHTML = html; flashDetail(); }
      }
      colButtons.forEach(function (b, i) {
        b.addEventListener('click', function () {
          if (active && active.type === 'col' && active.idx === i) { reset(); return; }
          clearHi();
          active = { type: 'col', idx: i };
          b.setAttribute('aria-pressed', 'true');
          showCol(i);
        });
      });
      $$('.heat__row', root).forEach(function (b) {
        b.addEventListener('click', function () {
          var idx = parseInt(b.getAttribute('data-heat-row'), 10);
          if (active && active.type === 'row' && active.idx === idx) { reset(); return; }
          clearHi();
          active = { type: 'row', idx: idx };
          b.setAttribute('aria-pressed', 'true');
          showRow(idx);
        });
      });
      sortButtons.forEach(function (b) {
        b.addEventListener('click', function () {
          var mode = b.getAttribute('data-heat-sort');
          sortButtons.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
          var arr = $$('tbody tr', tbody).slice();
          arr.sort(function (a, bb) {
            if (mode === 'split') {
              var z = (+bb.getAttribute('data-zero')) - (+a.getAttribute('data-zero'));
              if (z) return z;
              var sp = (+bb.getAttribute('data-spread')) - (+a.getAttribute('data-spread'));
              if (sp) return sp;
            }
            return (+a.getAttribute('data-heat-row')) - (+bb.getAttribute('data-heat-row'));
          });
          arr.forEach(function (tr) { tbody.appendChild(tr); });
          table.classList.toggle('is-split', mode === 'split');
        });
      });
    });
  }

  /* ── 질문별 1위 역전 보드 (홈·카테고리 페이지) ── */
  function initQBoard() {
    $$('[data-qboard]').forEach(function (root) {
      var tabs = $$('.qtile', root);
      var panels = $$('.qpanel', root);
      if (!tabs.length) return;
      function select(i, focus) {
        tabs.forEach(function (t, ti) {
          var on = ti === i;
          t.setAttribute('aria-selected', on ? 'true' : 'false');
          t.setAttribute('tabindex', on ? '0' : '-1');
          if (on && focus) t.focus();
        });
        panels.forEach(function (p, pi) { p.hidden = pi !== i; });
      }
      tabs.forEach(function (t, i) {
        t.addEventListener('click', function () { select(i, false); });
        t.addEventListener('keydown', function (e) {
          var k = e.key, n = tabs.length, next = null;
          if (k === 'ArrowRight' || k === 'ArrowDown') next = (i + 1) % n;
          else if (k === 'ArrowLeft' || k === 'ArrowUp') next = (i - 1 + n) % n;
          else if (k === 'Home') next = 0;
          else if (k === 'End') next = n - 1;
          if (next !== null) { e.preventDefault(); select(next, true); }
        });
      });
    });
  }

  /* ── 성적표 캔버스 (1080×1350, 프로그램북 표지 + 실물 티켓) ── */
  var CARD = {
    W: 1080, H: 1350, PAD: 72,
    PAPER: '#F5F2EA', CARD: '#FCFAF5', INK: '#1B1A17', MUTED: '#55514A', FAINT: '#6B675D',
    RULE: '#D5CFC1', RULE2: '#A9A191', ACCENT: '#AF361E', OK: '#215647', OKINK: '#F3F8F5',
    ACCINK: '#FFF8F3', OFF: '#757065'
  };
  var F_SERIF = '"Hahmlet", serif';
  var F_SANS = '"Pretendard", sans-serif';
  var F_MONO = '"IBM Plex Mono", "Pretendard", monospace';
  var cardFontsPromise = null;

  function ensureCardFonts() {
    if (cardFontsPromise) return cardFontsPromise;
    if (!document.fonts || !document.fonts.load) { cardFontsPromise = Promise.resolve(); return cardFontsPromise; }
    var specs = [
      '600 56px "Hahmlet"', '600 30px "Hahmlet"',
      '700 28px "Pretendard"', '600 17px "Pretendard"', '400 24px "Pretendard"',
      '600 104px "IBM Plex Mono"', '500 18px "IBM Plex Mono"'
    ];
    var jobs = specs.map(function (sp) {
      try { return document.fonts.load(sp, '가나다 ABC 123').catch(function () {}); }
      catch (e) { return Promise.resolve(); }
    });
    cardFontsPromise = Promise.all(jobs).then(function () {
      return document.fonts.ready ? document.fonts.ready.catch(function () {}) : null;
    }).catch(function () {});
    return cardFontsPromise;
  }

  function fitSize(ctx, text, weight, family, size, maxW, minSize) {
    var s = size;
    while (s > minSize) {
      ctx.font = weight + ' ' + s + 'px ' + family;
      if (ctx.measureText(text).width <= maxW) break;
      s -= 2;
    }
    ctx.font = weight + ' ' + s + 'px ' + family;
    return s;
  }

  function drawCardBarcode(ctx, x, y, w, h, seed) {
    var hsh = 2166136261;
    for (var i = 0; i < seed.length; i++) { hsh ^= seed.charCodeAt(i); hsh = (hsh * 16777619) >>> 0; }
    ctx.fillStyle = CARD.INK;
    var cx = x;
    while (cx < x + w) {
      hsh = (hsh * 1664525 + 1013904223) >>> 0;
      var bw = 2 + (hsh % 4);
      var gap = 2 + ((hsh >>> 8) % 3);
      if (cx + bw > x + w) break;
      ctx.fillRect(cx, y, bw, h);
      cx += bw + gap;
    }
  }

  function drawShareCard(canvas, m) {
    var W = CARD.W, H = CARD.H, PAD = CARD.PAD;
    var c = canvas.getContext('2d');
    if (!c) return;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = 1;
    c.textBaseline = 'alphabetic';

    /* 종이 지면 + 얇은 액자 헤어라인 */
    c.fillStyle = CARD.PAPER;
    c.fillRect(0, 0, W, H);
    c.strokeStyle = CARD.RULE;
    c.lineWidth = 2;
    c.strokeRect(28, 28, W - 56, H - 56);

    /* 매스트헤드 + 이중 가로선 */
    c.textAlign = 'left';
    c.font = '700 28px ' + F_SANS;
    c.fillStyle = CARD.INK;
    c.fillText('1위인데, 못 봅니다', PAD, 96);
    c.textAlign = 'right';
    c.font = '500 18px ' + F_MONO;
    c.fillStyle = CARD.MUTED;
    c.fillText('제' + m.week + ' · GenRank.com', W - PAD, 94);
    c.fillStyle = CARD.INK;
    c.fillRect(PAD, 118, W - 2 * PAD, 3);
    c.fillStyle = CARD.RULE2;
    c.fillRect(PAD, 126, W - 2 * PAD, 1.5);

    /* 내 OTT 딱지 — 버밀리온 1점 */
    c.textAlign = 'left';
    c.font = '600 24px ' + F_MONO;
    var kick = m.scopeWord;
    var kw = c.measureText(kick).width;
    c.strokeStyle = CARD.ACCENT;
    c.lineWidth = 2.5;
    c.strokeRect(PAD + 1.5, 156, Math.min(kw + 30, W - 2 * PAD - 3), 50);
    c.fillStyle = CARD.ACCENT;
    c.fillText(kick, PAD + 15, 190);
    c.textAlign = 'right';
    c.font = '500 22px ' + F_SANS;
    c.fillStyle = CARD.MUTED;
    c.fillText('볼 수 있음 ' + m.watch + '편' + (m.free ? ' · 무료 ' + m.free + '편' : ''), W - PAD, 188);

    /* 헤드라인 */
    c.textAlign = 'left';
    c.font = '600 50px ' + F_SERIF;
    c.fillStyle = CARD.INK;
    c.fillText('AI 6곳이 1위로 뽑은 ' + m.total + '편 중', PAD, 282);

    /* 큰 숫자 (IBM Plex Mono) */
    c.font = '600 250px ' + F_MONO;
    var numStr = String(m.miss);
    var nw = c.measureText(numStr).width;
    c.fillStyle = CARD.ACCENT;
    c.fillText(numStr, PAD - 10, 540);
    var tx = PAD + nw + 24;
    c.font = '600 86px ' + F_SERIF;
    c.fillStyle = CARD.INK;
    c.fillText('편 못 봄', tx, 448);
    c.font = '400 24px ' + F_SANS;
    c.fillStyle = CARD.MUTED;
    var subLine = m.miss === 0 ? (m.total + '편 모두 볼 수 있습니다') : ('볼 수 있음 ' + m.watch + '편' + (m.free ? ' (무료 ' + m.free + '편 포함)' : ''));
    c.fillText(subLine, tx, 496);

    /* 종이 티켓 — 절취선 + 반달 홈 + 스텁 */
    var TX = PAD, TY = 600, TW = W - 2 * PAD, TH = 610;
    c.fillStyle = CARD.CARD;
    c.fillRect(TX, TY, TW, TH);
    c.strokeStyle = CARD.RULE2;
    c.lineWidth = 2;
    c.strokeRect(TX, TY, TW, TH);
    var SX = TX + 110;
    [TY, TY + TH].forEach(function (cy) {
      c.beginPath();
      c.arc(SX, cy, 18, 0, Math.PI * 2);
      c.fillStyle = CARD.PAPER;
      c.fill();
    });
    c.save();
    c.strokeStyle = CARD.RULE2;
    c.lineWidth = 2;
    c.setLineDash([8, 8]);
    c.beginPath();
    c.moveTo(SX, TY + 20);
    c.lineTo(SX, TY + TH - 20);
    c.stroke();
    c.restore();

    /* 스텁 */
    var cx = TX + 55;
    c.textAlign = 'center';
    c.fillStyle = CARD.FAINT;
    c.font = '500 15px ' + F_MONO;
    c.fillText('NO.', cx, TY + 52);
    c.fillStyle = CARD.INK;
    c.font = '600 104px ' + F_MONO;
    c.fillText(String(m.miss), cx, TY + 170);
    c.font = '600 20px ' + F_SANS;
    c.fillStyle = CARD.ACCENT;
    c.fillText('못 봄', cx, TY + 206);
    c.font = '400 15px ' + F_MONO;
    c.fillStyle = CARD.FAINT;
    c.fillText(m.total + '편 중', cx, TY + 232);
    c.save();
    c.translate(cx, TY + TH - 30);
    c.rotate(-Math.PI / 2);
    c.textAlign = 'left';
    c.font = '500 14px ' + F_MONO;
    c.fillStyle = CARD.FAINT;
    if ('letterSpacing' in c) c.letterSpacing = '2px';
    c.fillText(m.week + ' · GenRank.com', 0, 5);
    if ('letterSpacing' in c) c.letterSpacing = '0px';
    c.restore();

    /* 작품 줄 — 도장 + 제목 + 어디에 있나 */
    var RX = SX + 28, RWR = TX + TW - 26, RW = RWR - RX;
    var top = TY + 12, rowH = (TH - 24) / m.rows.length;
    m.rows.forEach(function (r, ri) {
      var y = top + ri * rowH;
      c.fillStyle = CARD.RULE;
      c.fillRect(RX, y + rowH - 1, RW, 1);
      var sw = 108, sh = 34, sy = y + (rowH - sh) / 2;
      c.font = '600 17px ' + F_SANS;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      if (r.cls === 'on') {
        c.fillStyle = CARD.OK;
        c.fillRect(RX, sy, sw, sh);
        c.fillStyle = CARD.OKINK;
        c.fillText('볼 수 있음', RX + sw / 2, sy + sh / 2 + 1);
      } else if (r.cls === 'free') {
        c.fillStyle = CARD.ACCENT;
        c.fillRect(RX, sy, sw, sh);
        c.fillStyle = CARD.ACCINK;
        c.fillText('무료', RX + sw / 2, sy + sh / 2 + 1);
      } else {
        c.save();
        c.setLineDash([6, 4]);
        c.strokeStyle = CARD.OFF;
        c.lineWidth = 2;
        c.strokeRect(RX + 1, sy + 1, sw - 2, sh - 2);
        c.restore();
        c.fillStyle = CARD.OFF;
        c.fillText('못 봄', RX + sw / 2, sy + sh / 2 + 1);
        c.fillRect(RX + sw / 2 - 13, sy + sh / 2 + 10, 26, 1.5);
      }
      c.textBaseline = 'alphabetic';
      var metaW = 168;
      var maxTW = RW - sw - 16 - metaW - 10;
      var fs = fitSize(c, r.title, '600', F_SERIF, 29, maxTW, 18);
      c.textAlign = 'left';
      c.fillStyle = r.cls === 'off' ? CARD.MUTED : CARD.INK;
      c.fillText(r.title, RX + sw + 16, y + rowH / 2 + fs * 0.35);
      c.textAlign = 'right';
      c.fillStyle = CARD.MUTED;
      var mf = fitSize(c, r.meta, '400', F_SANS, 17, metaW, 12);
      c.fillText(r.meta, RWR, y + rowH / 2 + mf * 0.35);
    });

    /* 바닥 — 출처 · 주소 · 바코드 · 고지 */
    c.textAlign = 'left';
    c.fillStyle = CARD.ACCENT;
    c.fillRect(PAD, 1252, 10, 10);
    c.font = '600 34px ' + F_SERIF;
    c.fillStyle = CARD.INK;
    c.fillText('출처: GenRank.com', PAD + 20, 1276);
    c.textAlign = 'right';
    c.font = '500 18px ' + F_MONO;
    c.fillStyle = CARD.MUTED;
    c.fillText(m.url, W - PAD, 1274);
    drawCardBarcode(c, W - PAD - 150, 1294, 150, 16, m.slug + ':' + m.miss);
    c.textAlign = 'left';
    fitSize(c, m.fine, '400', F_SANS, 15, 760, 10);
    c.fillStyle = CARD.FAINT;
    c.fillText(m.fine, PAD, 1316);
  }

  /* ── 홈 앱 ──────────────────────────────────────── */
  function initHome() {
    var node = $('#dataset');
    if (!node) return;
    var ds;
    try { ds = JSON.parse(node.textContent); } catch (e) { return; }

    var OTT = ds.otts.map(function (o) { return o.key; });
    var OTT_NAME = {};
    ds.providers.forEach(function (p) { OTT_NAME[p.key] = p.name; });
    var PROVIDER = {};
    ds.providers.forEach(function (p) { PROVIDER[p.key] = p; });
    var workById = {};
    ds.works.forEach(function (w, i) { w._i = i; workById[w.id] = w; });
    var catByKey = {};
    ds.categories.forEach(function (c, i) { c._i = i; catByKey[c.key] = c; });
    var top1 = ds.top1_ids.map(function (id) { return workById[id]; }).filter(Boolean);
    var groupLabel = {};
    ds.groups.forEach(function (g) { groupLabel[g.key] = g.label; });

    var state = { otts: [], none: false, status: 'all', group: 'all', scope: 'top1' };
    try {
      var saved = JSON.parse(store.get(OTT_KEY) || '[]');
      if (Array.isArray(saved)) {
        if (saved.indexOf('none') >= 0) state.none = true;
        else state.otts = saved.filter(function (k) { return OTT.indexOf(k) >= 0; });
      }
    } catch (e) {}

    function saveState() { store.set(OTT_KEY, JSON.stringify(state.none ? ['none'] : state.otts)); }

    function primaryApp(w) { return w.appearances[0]; }
    function ottOffers(w) { return w.offers.filter(function (o) { return OTT.indexOf(o.ott) >= 0; }); }
    function freeOffers(w) { return w.offers.filter(function (o) { return o.kind === 'free' || o.kind === 'ads'; }); }
    function catShort(label) { return String(label || '').replace(/ (시리즈|프로그램)$/, ''); }

    /* 이 작품이 지금 선택에 대해 '볼 수 있음'인지 + 어떤 근거인지 */
    function avail(w) {
      var offers = ottOffers(w);
      var free = freeOffers(w);
      if (state.none) {
        return { watch: free.length > 0, cls: free.length ? 'free' : 'off', matched: free, free: free, anyOtt: offers };
      }
      if (state.otts.length === 0) {
        if (offers.length) return { watch: true, cls: 'on', matched: offers, free: free, anyOtt: offers };
        if (free.length) return { watch: false, cls: 'free', matched: [], free: free, anyOtt: offers };
        return { watch: false, cls: 'off', matched: [], free: free, anyOtt: offers };
      }
      var matched = offers.filter(function (o) { return state.otts.indexOf(o.ott) >= 0; });
      if (matched.length) return { watch: true, cls: 'on', matched: matched, free: free, anyOtt: offers };
      if (free.length && state.none) return { watch: true, cls: 'free', matched: [], free: free, anyOtt: offers };
      return { watch: false, cls: 'off', matched: [], free: free, anyOtt: offers };
    }

    function ottNames(list) {
      var seen = {};
      return list.map(function (o) { return OTT_NAME[o.ott] || o.ott; }).filter(function (n) {
        if (seen[n]) return false; seen[n] = true; return true;
      });
    }
    function selectedNames() { return state.otts.map(function (k) { return OTT_NAME[k]; }); }
    function scopeWorks() { return state.scope === 'top1' ? top1 : ds.works; }
    function inGroup(w) { return state.group === 'all' || primaryApp(w).group === state.group; }
    function inStatus(w, status) {
      var a = avail(w);
      if (status === 'all') return true;
      if (status === 'watch') return a.watch;
      if (status === 'miss') return !a.watch;
      if (status === 'free') return w.free;
      return true;
    }

    /* 성적표·계산기에 쓰는 한 줄 상태 */
    function statusOf(w) {
      var a = avail(w);
      var freeN = ottNames(a.free);
      var anyN = ottNames(a.anyOtt);
      if (a.cls === 'on') {
        var mn = ottNames(a.matched);
        return { cls: 'on', stamp: '볼 수 있음', meta: mn.join(' · '), where: mn.join(' · ') };
      }
      if (a.cls === 'free') {
        return { cls: 'free', stamp: '무료', meta: freeN.join(' · ') + ' 무료', where: freeN.join(' · ') + ' 무료' };
      }
      var sel = selectedNames();
      var other = anyN.filter(function (nm) { return sel.indexOf(nm) < 0; });
      if (state.none) {
        return { cls: 'off', stamp: '못 봄', meta: freeN.length ? freeN.join(' · ') + ' 무료' : '국내 OTT 없음', where: '구독 없이 볼 수 없음' };
      }
      if (state.otts.length) {
        if (other.length) return { cls: 'off', stamp: '못 봄', meta: other.join(' · ') + '에 있음', where: other.join(' · ') + '에 있음' };
        if (freeN.length) return { cls: 'off', stamp: '못 봄', meta: freeN.join(' · ') + ' 무료', where: freeN.join(' · ') + ' 무료' };
        return { cls: 'off', stamp: '못 봄', meta: '국내 OTT 없음', where: '국내 OTT 없음' };
      }
      /* 선택 없음(국내 OTT 전체 기준) */
      if (freeN.length) return { cls: 'off', stamp: '못 봄', meta: freeN.join(' · ') + ' 무료', where: freeN.join(' · ') + ' 무료' };
      return { cls: 'off', stamp: '못 봄', meta: '국내 OTT 없음', where: '국내 OTT 없음' };
    }

    function verdictHTML(w) {
      var a = avail(w);
      var k, v;
      if (a.cls === 'on') {
        k = '볼 수 있음';
        v = ottNames(a.matched).join(' · ');
        return '<p class="verdict verdict--on" data-verdict><span class="verdict__k">' + esc(k) + '</span><span class="verdict__v">' + esc(v) + '</span></p>';
      }
      if (a.cls === 'free') {
        k = '무료';
        if (state.none) v = ottNames(a.free).join(' · ');
        else v = 'OTT 없음 · ' + ottNames(a.free).join(' · ');
        return '<p class="verdict verdict--free" data-verdict><span class="verdict__k">' + esc(k) + '</span><span class="verdict__v">' + esc(v) + '</span></p>';
      }
      k = '못 봄';
      if (state.none) v = '구독 없이 볼 수 없음';
      else if (state.otts.length) {
        var other = ottNames(a.anyOtt).filter(function (n) { return selectedNames().indexOf(n) < 0; });
        v = other.length ? ('내 OTT엔 없음 · ' + other.join(' · ') + '에 있음') : '국내 OTT 없음';
        if (a.free.length) v += ' · ' + ottNames(a.free).join(' · ') + ' 무료';
      } else {
        v = a.free.length ? ('국내 OTT 없음 · ' + ottNames(a.free).join(' · ') + ' 무료') : '국내 OTT 없음';
      }
      return '<p class="verdict verdict--off" data-verdict><span class="verdict__k">' + esc(k) + '</span><span class="verdict__v">' + esc(v) + '</span></p>';
    }

    function actionsHTML(w) {
      var a = avail(w);
      var html = '';
      if (a.cls === 'on' && a.matched.length) {
        var o = a.matched[0];
        html += '<a class="play" href="' + esc(o.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[o.ott] || o.ott) + '에서 보기') + '</a>';
      } else if (a.cls === 'free' && a.free.length) {
        var f = a.free[0];
        html += '<a class="play" href="' + esc(f.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[f.ott] || f.ott) + '에서 보기') + '</a>';
      } else {
        html += '<a class="play play--ghost" href="' + esc(w.genrank_url) + '" target="_blank" rel="noopener">GenRank에서 보기</a>';
      }
      html += '<button class="more" type="button" data-open="' + esc(w.id) + '" aria-haspopup="dialog" aria-controls="drawer">어디서 보기</button>';
      return html;
    }

    function votesHTML(w) {
      var p = primaryApp(w);
      var cat = catByKey[p.category];
      var mm = cat && cat.model_mentions;
      if (!mm) return '';
      var row = mm.rows.filter(function (r) { return r.name === w.title; })[0];
      if (!row) return '';
      var svc = {};
      ds.meta.panel.forEach(function (x) { svc[x.key] = x; });
      var mx = Math.max.apply(null, row.counts) || 1;
      var labels = [], cells = [];
      mm.order.forEach(function (k, i) {
        var c = row.counts[i];
        labels.push((svc[k] ? svc[k].service : k) + ' ' + c + '회');
        var cl = c === 0 ? 'v0' : (c / mx <= .34 ? 'v1' : (c / mx <= .62 ? 'v2' : (c / mx < 1 ? 'v3' : 'v4')));
        cells.push('<i class="' + cl + '"></i>');
      });
      var mentioned = row.counts.filter(function (c) { return c > 0; }).length;
      return '<p class="ticket__votes" title="' + esc(labels.join(' · ')) + '">' +
        '<span class="votes__label">AI 6곳 언급</span>' +
        '<span class="votes__cells" aria-hidden="true">' + cells.join('') + '</span>' +
        '<span class="votes__sum"><b>' + mentioned + '</b>/' + row.counts.length + '곳</span></p>';
    }

    function ticketHTML(w) {
      var p = primaryApp(w);
      var rest = p.rank > 1;
      var moved = (p.previous_rank && p.previous_rank !== p.rank)
        ? '<span class="k-up">지난주 ' + p.previous_rank + '위에서 ' + p.rank + '위</span>'
        : '';
      var extra = '';
      if (w.year) extra += '<span>' + esc(w.year) + '</span>';
      if (w.note) extra += '<span>' + esc(w.note) + '</span>';
      return '' +
        '<li class="ticket' + (rest ? ' ticket--rest' : '') + '" data-work="' + esc(w.id) + '" data-rank="' + p.rank + '" data-group="' + esc(p.group) + '">' +
          '<div class="ticket__stub" aria-hidden="true">' +
            '<span class="ticket__no">No.</span>' +
            '<span class="ticket__rank">' + p.rank + '</span>' +
            '<span class="ticket__unit">' + p.rank + '위</span>' +
            '<span class="ticket__week">' + esc(ds.meta.week_label) + '</span>' +
          '</div>' +
          '<div class="ticket__main">' +
            '<p class="ticket__kicker">' +
              '<a class="ticket__cat" href="c/' + esc(p.category) + '/index.html">' + esc(p.category_label) + '</a>' +
              '<span>점수 ' + p.score.toFixed(1) + '</span>' + moved +
            '</p>' +
            '<h3 class="ticket__title"><a href="w/' + esc(w.id) + '/index.html">' + esc(w.title) + '</a></h3>' +
            '<p class="ticket__meta">' + extra + '</p>' +
            votesHTML(w) +
          '</div>' +
          '<div class="ticket__side">' + verdictHTML(w) +
            '<div class="ticket__actions">' + actionsHTML(w) + '</div>' +
          '</div>' +
        '</li>';
    }

    function visibleWorks() {
      var list = scopeWorks().filter(function (w) { return inGroup(w) && inStatus(w, state.status); });
      list.sort(function (a, b) {
        var pa = primaryApp(a), pb = primaryApp(b);
        if (state.otts.length || state.none) {
          var wa = avail(a).watch ? 0 : 1, wb = avail(b).watch ? 0 : 1;
          if (wa !== wb) return wa - wb;
        }
        if (state.scope === 'top1') return catByKey[pa.category]._i - catByKey[pb.category]._i;
        if (pa.rank !== pb.rank) return pa.rank - pb.rank;
        return catByKey[pa.category]._i - catByKey[pb.category]._i;
      });
      return list;
    }

    function announce(msg) {
      var el = $('#srStatus');
      if (el) el.textContent = msg;
    }
    function describeState() {
      var w = parseInt($('#cntWatch').textContent, 10) || 0;
      var m = parseInt($('#cntMiss').textContent, 10) || 0;
      var cnt = $('#listCount') ? $('#listCount').textContent : '';
      var tail = cnt ? ' 목록에 ' + cnt + ' 보임.' : '';
      if (state.none) return '구독 없음으로 선택했습니다. 무료로 볼 수 있는 1위 ' + w + '편.' + tail;
      var names = selectedNames();
      if (!names.length) return 'OTT 선택을 비웠습니다. 국내 OTT 전체 기준 볼 수 있음 ' + w + '편, 못 봄 ' + m + '편.' + tail;
      return names.join(', ') + ' 선택. 1위 ' + (w + m) + '편 가운데 볼 수 있음 ' + w + '편, 못 봄 ' + m + '편.' + tail;
    }
    function setFigure(sel, val) {
      var el = $(sel);
      if (!el) return;
      var s = String(val);
      if (el.textContent === s) return;
      el.textContent = s;
      el.classList.remove('bump');
      void el.offsetWidth;
      el.classList.add('bump');
    }

    function updateBoard() {
      var names = selectedNames();
      var scopeLine;
      if (state.none) scopeLine = '구독 없음 — 무료로 볼 수 있는 것만';
      else if (!names.length) scopeLine = 'OTT를 아직 고르지 않음 — 국내 OTT 전체 기준';
      else scopeLine = '선택: ' + names.join(' · ');
      $('#boardScope').textContent = scopeLine;

      var watch = 0, miss = 0, free = 0;
      top1.forEach(function (w) {
        var a = avail(w);
        if (a.watch) watch++; else miss++;
        if (w.free) free++;
      });
      setFigure('#cntWatch', watch);
      setFigure('#cntMiss', miss);
      setFigure('#cntFree', free);

      /* 편성 비율 막대: 시청 가능(비무료) · 무료 · 못 봄 */
      var freeIn = 0, freeOut = 0;
      top1.forEach(function (w) {
        if (!w.free) return;
        if (avail(w).watch) freeIn++; else freeOut++;
      });
      function setBar(sel, val) {
        var el = $(sel);
        if (!el) return;
        el.style.display = val > 0 ? '' : 'none';
        el.style.flexGrow = String(Math.max(val, 0));
      }
      setBar('#barOn', watch - freeIn);
      setBar('#barFree', freeIn + freeOut);
      setBar('#barOff', miss - freeOut);


      var line;
      if (state.none) {
        var namesFree = top1.filter(function (w) { return avail(w).watch; }).map(function (w) { return '「' + w.title + '」'; });
        line = watch
          ? '구독 없이 무료로 볼 수 있는 1위 <strong>' + watch + '편</strong> — ' + esc(namesFree.join(', ')) + '.'
          : '구독 없이 무료로 볼 수 있는 1위가 없습니다.';
      } else if (!names.length) {
        line = 'OTT를 하나 고르면 내 기준으로 바로 다시 셉니다. 아래 <strong>' + ds.stats.top1_count + '편</strong>의 국내 제공 현황을 먼저 보여 드립니다.';
      } else {
        line = '<strong>' + esc(names.join(' · ')) + '</strong>에서 1위 <strong>' + watch + '편</strong>을 바로 볼 수 있고, <strong>' + miss + '편</strong>은 내 OTT에 없습니다.';
      }
      $('#boardLine').innerHTML = line;

      var heroOtt = names.length === 1 ? names[0] : '내 OTT';
      if (state.none) heroOtt = '내 OTT';
      $('#heroOtt').textContent = heroOtt;
    }

    function updateTabs() {
      var base = scopeWorks().filter(inGroup);
      var counts = { all: base.length, watch: 0, miss: 0, free: 0 };
      base.forEach(function (w) {
        var a = avail(w);
        if (a.watch) counts.watch++; else counts.miss++;
        if (w.free) counts.free++;
      });
      $$('.tab').forEach(function (t) {
        var s = t.getAttribute('data-status');
        t.setAttribute('aria-pressed', s === state.status ? 'true' : 'false');
        var sp = $('span', t);
        if (sp) sp.textContent = counts[s];
      });
      $$('.pill').forEach(function (p) {
        p.setAttribute('aria-pressed', p.getAttribute('data-group') === state.group ? 'true' : 'false');
      });
      $$('.seg[data-scope]').forEach(function (s) {
        s.setAttribute('aria-pressed', s.getAttribute('data-scope') === state.scope ? 'true' : 'false');
      });
      $$('.chip[data-ott]').forEach(function (c) {
        var k = c.getAttribute('data-ott');
        var on = k === 'none' ? state.none : (!state.none && state.otts.indexOf(k) >= 0);
        c.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }

    function fallbackHTML() {
      if (!state.otts.length) return { html: '', items: [] };
      var items = ds.works.filter(function (w) {
        if (primaryApp(w).rank === 1) return false;
        if (state.group !== 'all' && primaryApp(w).group !== state.group) return false;
        return ottOffers(w).some(function (o) { return state.otts.indexOf(o.ott) >= 0; });
      });
      items.sort(function (a, b) { return primaryApp(a).rank - primaryApp(b).rank; });
      items = items.slice(0, 6);
      var html = items.map(function (w) {
        var p = primaryApp(w);
        var o = ottOffers(w).filter(function (x) { return state.otts.indexOf(x.ott) >= 0; })[0];
        return '<li><a class="fallback__name" href="w/' + esc(w.id) + '/index.html">' + esc(w.title) + '</a>' +
          '<span class="fallback__meta">' + esc(p.category_label) + ' ' + p.rank + '위 · ' + esc(OTT_NAME[o.ott] || o.ott) + '</span></li>';
      }).join('');
      return { html: html, items: items };
    }

    /* ── OTT 한계가치 계산기: "1개 더 구독하면" ── */
    function watchedWith(w, keys, none) {
      if (none) return freeOffers(w).length > 0;
      if (!keys.length) return false;
      return ottOffers(w).some(function (o) { return keys.indexOf(o.ott) >= 0; });
    }
    function marginalData() {
      var baseNone = state.none;
      var baseKeys = state.none ? [] : state.otts.slice();
      var baseWatched = 0;
      top1.forEach(function (w) { if (watchedWith(w, baseKeys, baseNone)) baseWatched++; });
      var activeSet = {};
      baseKeys.forEach(function (k) { activeSet[k] = 1; });
      var cands = OTT.filter(function (k) { return !activeSet[k]; }).map(function (k) {
        var gained = top1.filter(function (w) {
          return !watchedWith(w, baseKeys, baseNone) && ottOffers(w).some(function (o) { return o.ott === k; });
        });
        var gainedAll = ds.works.filter(function (w) {
          if (!ottOffers(w).some(function (o) { return o.ott === k; })) return false;
          return !watchedWith(w, baseKeys, baseNone);
        });
        return { key: k, name: OTT_NAME[k], gained: gained, gainedAll: gainedAll };
      });
      cands.sort(function (a, b) {
        if (b.gained.length !== a.gained.length) return b.gained.length - a.gained.length;
        if (b.gainedAll.length !== a.gainedAll.length) return b.gainedAll.length - a.gainedAll.length;
        return OTT.indexOf(a.key) - OTT.indexOf(b.key);
      });
      return { baseNone: baseNone, baseKeys: baseKeys, baseWatched: baseWatched, cands: cands };
    }
    function marginalRowHTML(c, maxg) {
      var g = c.gained.length;
      var pct = Math.round(100 * g / (maxg || 1));
      var newTxt = g
        ? esc(c.gained.slice(0, 2).map(function (w) { return w.title; }).join(' · ')) + (g > 2 ? ' 외 ' + (g - 2) + '편' : '')
        : '새로 열리는 1위 없음';
      return '<li class="mrow"><button class="mrow__btn' + (g ? '' : ' mrow__btn--zero') + '" type="button" data-add-ott="' + esc(c.key) + '" ' +
        'aria-label="' + esc(c.name) + ' 추가 — 1위 ' + g + '편 새로 열림, 1~5위 ' + c.gainedAll.length + '편">' +
        '<span class="mrow__name">' + esc(c.name) + '</span>' +
        '<span class="mrow__gain"><span class="mrow__delta"><b>+' + g + '</b>편 열림</span>' +
        '<span class="mrow__track"><i style="width:' + pct + '%"></i></span>' +
        '<small>1~5위 +' + c.gainedAll.length + '편</small></span>' +
        '<span class="mrow__new">' + newTxt + '</span>' +
        '<span class="mrow__cta" aria-hidden="true">추가</span>' +
        '</button></li>';
    }
    function renderMarginal() {
      var listEl = $('#addOneList'), nowEl = $('#addOneNow'), countEl = $('#addOneCount');
      if (!listEl || !nowEl) return;
      var d = marginalData();
      var chips;
      if (state.none) chips = '<span class="marginal__nochip">구독 없음 — 무료로 볼 수 있는 것만</span>';
      else if (!d.baseKeys.length) chips = '<span class="marginal__nochip">아직 없음 — OTT를 고르지 않았습니다</span>';
      else chips = d.baseKeys.map(function (k) {
        return '<button class="mchip" type="button" data-rm-ott="' + esc(k) + '" aria-label="' + esc(OTT_NAME[k]) + ' 빼기">' +
          esc(OTT_NAME[k]) + ' <span aria-hidden="true">×</span></button>';
      }).join('');
      nowEl.innerHTML = chips;
      if (countEl) {
        if (d.baseNone) countEl.textContent = '무료로 볼 수 있는 1위 ' + d.baseWatched + '편';
        else if (!d.baseKeys.length) countEl.textContent = '0편에서 시작 — 아래에서 한 곳을 눌러 보세요';
        else countEl.textContent = '지금 1위 ' + d.baseWatched + '편 볼 수 있음 · ' + (top1.length - d.baseWatched) + '편 못 봄';
      }
      var emptyEl = $('#addOneEmpty');
      if (!d.cands.length) {
        listEl.innerHTML = '';
        if (emptyEl) {
          emptyEl.hidden = false;
          emptyEl.textContent = '7곳 모두 구독 중입니다 — 이번 주 1위 ' + top1.length + '편 가운데 ' + d.baseWatched + '편을 볼 수 있습니다.';
        }
        return;
      }
      if (emptyEl) emptyEl.hidden = true;
      var maxg = Math.max.apply(null, d.cands.map(function (c) { return c.gained.length; }).concat([1]));
      listEl.innerHTML = d.cands.map(function (c) { return marginalRowHTML(c, maxg); }).join('');
    }
    function announceMarginal(msg) {
      var el = $('#addOneStatus');
      if (el) el.textContent = msg;
    }
    var addSec = $('#addone');
    if (addSec) {
      addSec.addEventListener('click', function (e) {
        var add = e.target.closest('[data-add-ott]');
        if (add) {
          var k = add.getAttribute('data-add-ott');
          if (state.none) { state.none = false; state.otts = [k]; }
          else if (state.otts.indexOf(k) < 0) state.otts.push(k);
          saveState();
          render();
          var after = marginalData();
          announceMarginal((OTT_NAME[k] || k) + ' 추가 — 지금 1위 ' + after.baseWatched + '편을 볼 수 있습니다.');
          return;
        }
        var rm = e.target.closest('[data-rm-ott]');
        if (rm) {
          var rk = rm.getAttribute('data-rm-ott');
          var idx = state.otts.indexOf(rk);
          if (idx >= 0) state.otts.splice(idx, 1);
          state.none = false;
          saveState();
          render();
          var after2 = marginalData();
          announceMarginal((OTT_NAME[rk] || rk) + ' 제외 — 지금 1위 ' + after2.baseWatched + '편을 볼 수 있습니다.');
        }
      });
    }

    /* ── 내 성적표(공유 카드) ─────────────────────── */
    var shareSec = $('#sharecard');
    var SITE_URL = shareSec ? (shareSec.getAttribute('data-site-url') || '') : '';

    function cardModel() {
      var label, slug, scopeWord, headlineScope;
      if (state.none) { label = '구독 없음'; slug = 'none'; scopeWord = '내 OTT: 구독 없음'; headlineScope = '구독 없음'; }
      else if (!state.otts.length) { label = 'OTT 미선택'; slug = 'all'; scopeWord = '내 OTT: 미선택'; headlineScope = '국내 OTT 전체 기준'; }
      else { label = selectedNames().join(' + '); slug = state.otts.join('-'); scopeWord = '내 OTT: ' + label; headlineScope = '내 OTT: ' + label; }
      var rows = top1.map(function (w) {
        var p = primaryApp(w);
        var a = avail(w);
        var d = statusOf(w);
        return { id: w.id, title: w.title, cat: catShort(p.category_label), rank: p.rank, cls: d.cls, stamp: d.stamp, meta: d.meta, where: d.where, watch: a.watch };
      });
      var ord = { on: 0, free: 1, off: 2 };
      rows.sort(function (a, b) { return ord[a.cls] - ord[b.cls]; });
      var miss = 0, watch = 0, free = 0;
      rows.forEach(function (r) { if (r.watch) watch++; else miss++; if (r.cls === 'free') free++; });
      var sample = ds.meta.availability_source === 'sample';
      return {
        label: label, slug: slug, scopeWord: scopeWord, headlineScope: headlineScope,
        rows: rows, miss: miss, watch: watch, free: free, total: rows.length,
        week: ds.meta.week_label, edition: ds.meta.edition_date, method: ds.meta.methodology_version,
        url: SITE_URL, sample: sample,
        fine: 'GenRank.com ' + ds.meta.week_label + ' 실측 순위 · OTT 제공 정보는 ' + (sample ? '샘플(가상)' : 'TMDB 실측') + ' · AI 추천 1위는 품질·판매 순위가 아님'
      };
    }

    function cardLineHTML(m) {
      var head = '<span class="sharecard__scope">' + esc(m.headlineScope) + '</span> AI 6곳이 1위로 뽑은 ' + m.total + '편 중 <strong>' + m.miss + '편 못 봄</strong>';
      if (!state.none && !state.otts.length) {
        return head + ' — OTT를 고르면 「내 OTT: 넷플릭스」처럼 문구와 그림이 바로 바뀝니다.';
      }
      var tail = ' · 볼 수 있음 ' + m.watch + '편' + (m.free ? ' (무료 ' + m.free + '편)' : '');
      return head + tail;
    }

    function cardCopyText(m) {
      var lines = [];
      lines.push(m.headlineScope);
      lines.push('AI 6곳이 1위로 뽑은 ' + m.total + '편 중 ' + m.miss + '편 못 봄 (볼 수 있음 ' + m.watch + '편' + (m.free ? ', 그중 무료 ' + m.free + '편' : '') + ')');
      var on = m.rows.filter(function (r) { return r.watch; });
      var off = m.rows.filter(function (r) { return !r.watch; });
      if (on.length) {
        lines.push('');
        lines.push('볼 수 있음 (' + on.length + ')');
        on.forEach(function (r) { lines.push('- ' + r.title + ' · ' + r.cat + ' ' + r.rank + '위 · ' + r.where); });
      }
      if (off.length) {
        lines.push('');
        lines.push('못 봄 (' + off.length + ')');
        off.forEach(function (r) { lines.push('- ' + r.title + ' · ' + r.cat + ' ' + r.rank + '위 · ' + r.meta); });
      }
      lines.push('');
      lines.push('출처: GenRank.com · ' + m.week + ' · https://' + m.url + '/');
      return lines.join('\n');
    }

    function setShareStatus(msg) {
      var el = $('#shareStatus');
      if (el) el.textContent = msg;
    }

    function renderShare() {
      var canvas = $('#shareCanvas');
      if (!canvas) return;
      var m = cardModel();
      var line = $('#shareLine');
      if (line) line.innerHTML = cardLineHTML(m);
      drawShareCard(canvas, m);
      canvas.setAttribute('aria-label', m.headlineScope + ' — AI 6곳이 1위로 뽑은 ' + m.total + '편 중 ' + m.miss + '편 못 봄');
    }

    var shareBusy = false;
    function downloadCard() {
      var canvas = $('#shareCanvas');
      if (!canvas || shareBusy) return;
      shareBusy = true;
      setShareStatus('성적표 이미지를 만드는 중…');
      var btn = $('#shareSave');
      if (btn) btn.setAttribute('aria-busy', 'true');
      var m = cardModel();
      var name = 'genrank-ott-scorecard-' + m.slug + '.png';
      function release() { shareBusy = false; if (btn) btn.removeAttribute('aria-busy'); }
      ensureCardFonts().then(function () {
        drawShareCard(canvas, m);
        function saveBlob(blob) {
          if (!blob) { release(); setShareStatus('이미지를 만들지 못했습니다. 다시 눌러 주세요.'); return; }
          var url = URL.createObjectURL(blob);
          var a = document.createElement('a');
          a.href = url; a.download = name;
          document.body.appendChild(a);
          a.click();
          setTimeout(function () { URL.revokeObjectURL(url); if (a.parentNode) a.parentNode.removeChild(a); }, 1500);
          release();
          setShareStatus('성적표 이미지를 저장했습니다 — ' + name + ' (1080×1350 PNG)');
        }
        if (canvas.toBlob) canvas.toBlob(saveBlob, 'image/png');
        else {
          var a2 = document.createElement('a');
          a2.href = canvas.toDataURL('image/png'); a2.download = name;
          document.body.appendChild(a2); a2.click(); document.body.removeChild(a2);
          release();
          setShareStatus('성적표 이미지를 저장했습니다 — ' + name);
        }
      });
    }

    function fallbackCopy(t) {
      var ta = document.createElement('textarea');
      ta.value = t;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      return ok;
    }
    function copyCard() {
      var text = cardCopyText(cardModel());
      function done(ok) {
        setShareStatus(ok ? '성적표 문구를 복사했습니다 — X·인스타·스레드에 붙여 넣으세요.' : '복사가 막혔습니다. 문구 영역을 길게 눌러 직접 복사해 주세요.');
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
      } else done(fallbackCopy(text));
    }
    var saveBtn = $('#shareSave'), copyBtn = $('#shareCopy'), nativeBtn = $('#shareNative');
    if (saveBtn) saveBtn.addEventListener('click', downloadCard);
    if (copyBtn) copyBtn.addEventListener('click', copyCard);
    if (nativeBtn && navigator.share) {
      nativeBtn.hidden = false;
      nativeBtn.addEventListener('click', function () {
        var m = cardModel();
        var text = cardCopyText(m);
        var canvas = $('#shareCanvas');
        setShareStatus('공유 창을 여는 중…');
        ensureCardFonts().then(function () {
          drawShareCard(canvas, m);
          function done() { setShareStatus('공유 창을 닫았습니다.'); }
          if (canvas.toBlob) {
            canvas.toBlob(function (blob) {
              var file = blob ? new File([blob], 'genrank-ott-scorecard-' + m.slug + '.png', { type: 'image/png' }) : null;
              if (file && navigator.canShare && navigator.canShare({ files: [file] })) {
                navigator.share({ files: [file], text: text, title: '1위인데, 못 봅니다 — 내 OTT 성적표' }).then(done, done);
              } else {
                navigator.share({ text: text, title: '1위인데, 못 봅니다 — 내 OTT 성적표' }).then(done, done);
              }
            }, 'image/png');
          } else {
            navigator.share({ text: text }).then(done, done);
          }
        });
      });
    }

    function render() {
      updateTabs();
      updateBoard();
      var list = visibleWorks();
      var ol = $('#tickets');
      ol.innerHTML = list.map(ticketHTML).join('');
      ol.classList.remove('is-fresh');
      void ol.offsetWidth;
      ol.classList.add('is-fresh');

      var scopeLabel = state.scope === 'top1' ? '이번 주 1위' : '1~5위';
      $('#listTitle').innerHTML = esc(scopeLabel) + ' <span id="listCount">' + list.length + '편</span>';

      var empty = $('#empty');
      if (list.length === 0) {
        empty.hidden = false;
        var names = selectedNames();
        var title, txt;
        if (state.otts.length && state.status === 'watch') {
          title = names.join(' · ') + '에서는 이 조건의 1위를 지금 볼 수 없습니다';
          txt = 'OTT를 바꾸거나 범위를 넓혀 보세요.';
        } else if (state.none && state.status === 'watch') {
          title = '구독 없이 볼 수 있는 1위가 없습니다';
          txt = 'OTT 구독이 없으면 이번 주 1위는 못 봅니다. 무료 탭에서 무료로 공개된 작품을 확인하세요.';
        } else {
          title = '이 조건에 맞는 작품이 없습니다';
          txt = '상태나 분야를 "전체"로 돌려 보세요.';
        }
        $('#emptyKicker').textContent = state.none ? '구독 없음' : (names.length ? names.join(' · ') : 'OTT 미선택');
        $('#emptyTitle').textContent = title;
        $('#emptyTxt').textContent = txt;
        var fb = (state.scope === 'top1' && state.status === 'watch') ? fallbackHTML() : { html: '', items: [] };
        var acts = '';
        if (fb.items.length) acts += '<button class="btn btn--solid" type="button" data-act="scope-all">1~5위 ' + fb.items.length + '편 보기</button>';
        acts += '<button class="btn" type="button" data-act="reset">조건 지우기</button>';
        $('#emptyActions').innerHTML = acts;
        var fbTitle = $('#fallbackTitle');
        if (fbTitle) {
          fbTitle.hidden = !fb.items.length;
          fbTitle.textContent = fb.items.length ? ('대신, 2~5위 가운데 지금 볼 수 있는 것 — ' + fb.items.length + '편') : '';
        }
        $('#fallback').innerHTML = fb.html;
      } else {
        empty.hidden = true;
        $('#fallback').innerHTML = '';
        var fbh = $('#fallbackTitle');
        if (fbh) fbh.hidden = true;
      }
      renderMarginal();
      renderShare();
    }

    /* 칩 · 필터 이벤트 */
    $('#ottChips').addEventListener('click', function (e) {
      var chip = e.target.closest('.chip[data-ott]');
      if (!chip) return;
      var k = chip.getAttribute('data-ott');
      if (k === 'none') {
        state.none = !state.none;
        if (state.none) state.otts = [];
      } else {
        state.none = false;
        var i = state.otts.indexOf(k);
        if (i >= 0) state.otts.splice(i, 1); else state.otts.push(k);
      }
      saveState();
      render();
      announce(describeState());
    });
    $$('.tab').forEach(function (t) {
      t.addEventListener('click', function () {
        state.status = t.getAttribute('data-status');
        render();
        announce((t.firstChild && t.firstChild.textContent || '').trim() + ' 필터 — ' + $('#listCount').textContent + ' 보임.');
      });
    });
    $$('.pill').forEach(function (p) {
      p.addEventListener('click', function () {
        state.group = p.getAttribute('data-group');
        render();
        announce('분야 ' + p.textContent.trim() + ' — ' + $('#listCount').textContent + ' 보임.');
      });
    });
    $$('.seg[data-scope]').forEach(function (s) {
      s.addEventListener('click', function () {
        state.scope = s.getAttribute('data-scope');
        render();
        announce((state.scope === 'all' ? '1~5위까지' : '1위만') + ' — ' + $('#listCount').textContent + ' 보임.');
      });
    });
    $('#emptyActions').addEventListener('click', function (e) {
      var b = e.target.closest('[data-act]');
      if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'scope-all') { state.scope = 'all'; state.status = 'watch'; }
      if (act === 'reset') { state.status = 'all'; state.group = 'all'; }
      render();
      announce(describeState());
    });

    /* ── 서랍(상세) ──────────────────────────────── */
    var drawer = $('#drawer'), scrim = $('#scrim'), drawerBody = $('#drawerBody');
    var lastFocus = null;

    function privateVoteLine(cat, w) {
      if (!cat || !cat.model_mentions) return null;
      var mm = cat.model_mentions;
      var row = mm.rows.filter(function (r) { return r.name === w.title; })[0];
      if (!row) return null;
      var order = mm.order;
      var services = {};
      ds.meta.panel.forEach(function (p) { services[p.key] = p; });
      var head = order.map(function (k) {
        var p = services[k] || { service: k, model: '' };
        return '<th scope="col">' + esc(p.service) + '<span>' + esc(p.model) + '</span></th>';
      }).join('');
      var max = Math.max.apply(null, row.counts);
      var tds = order.map(function (k, i) {
        var c = row.counts[i];
        if (c === 0) return '<td class="zero">0</td>';
        var alpha = 0.12 + 0.6 * (c / (max || 1));
        var clr = alpha >= 0.45 ? 'var(--paper)' : 'var(--ink)';
        return '<td class="hot" style="background:rgba(var(--heat-ink),' + alpha.toFixed(2) + ');color:' + clr + '">' + c + '</td>';
      }).join('');
      var mentioned = row.counts.filter(function (c) { return c > 0; }).length;
      var zeros = order.filter(function (k, i) { return row.counts[i] === 0; }).map(function (k) { return services[k] ? services[k].service : k; });
      return '' +
        '<div class="dw__sec">' +
          '<h3 class="dw__h">AI 6곳 표심 — ' + esc(cat.label) + ' · ' + esc(mm.unit) + '</h3>' +
          '<div class="tablewrap"><table class="dw__votes"><thead><tr><th scope="col">작품</th>' + head + '</tr></thead>' +
          '<tbody><tr><th scope="row">' + esc(w.title) + '</th>' + tds + '</tr></tbody></table></div>' +
          '<p class="dw__vote-line">6곳 중 <b>' + mentioned + '곳</b>이 답변에서 이 작품을 언급했습니다' +
            (zeros.length ? ' · 0회: ' + esc(zeros.join(', ')) : '') + '. (' + esc(mm.window) + ', ' + esc(mm.unit) + ')</p>' +
          '<p class="note">' + esc(cat.label) + ' 상위 10개 작품 표심은 <a href="c/' + esc(cat.key) + '/index.html#taste">카테고리 페이지</a>에서 볼 수 있습니다.</p>' +
        '</div>';
    }

    function drawerHTML(w) {
      var p = primaryApp(w);
      var cat = catByKey[p.category];
      var a = avail(w);
      var h = '';
      h += '<p class="dw__kicker">' + esc(p.category_label) + ' · ' + p.rank + '위 · ' + esc(ds.meta.week_label) + '</p>';
      h += '<h2 id="drawerTitle" class="dw__title">' + esc(w.title) + '</h2>';
      var sub = [];
      if (w.year) sub.push(w.year);
      if (w.note) sub.push(w.note);
      sub.push('GenRank 점수 ' + p.score.toFixed(1));
      if (p.previous_rank) sub.push('지난주 ' + p.previous_rank + '위');
      h += '<p class="dw__sub">' + esc(sub.join(' · ')) + '</p>';
      if (w.availability_source === 'sample') {
        h += '<p class="dw__sample">샘플 모드 — OTT 제공 정보는 아직 가상(샘플)입니다. 확인일 ' + esc(w.availability_verified_at || ds.meta.availability_verified_at) + ' · TMDB 키 연결 후 실측으로 바뀝니다.</p>';
      }

      /* 판정 */
      var vk, vv, vcls = a.cls === 'on' ? 'on' : (a.cls === 'off' ? 'off' : 'free');
      if (a.cls === 'on') { vk = '볼 수 있습니다'; vv = ottNames(a.matched).join(' · ') + '에서 지금 볼 수 있습니다'; }
      else if (a.cls === 'free') { vk = '무료로 볼 수 있습니다'; vv = ottNames(a.free).join(' · ') + '에서 무료 공개 중' + (ottOffers(w).length === 0 ? ' (OTT 아님)' : ''); }
      else {
        vk = '볼 수 없습니다';
        if (state.otts.length) {
          var other = ottNames(a.anyOtt).filter(function (n) { return selectedNames().indexOf(n) < 0; });
          vv = other.length ? '내 OTT에는 없고, ' + other.join(' · ') + '에 있습니다' : '국내 OTT에서 볼 수 있는 곳이 확인되지 않았습니다';
        } else {
          vv = '국내 OTT에서 볼 수 있는 곳이 확인되지 않았습니다';
        }
      }
      h += '<div class="dw__verdict dw__verdict--' + vcls + '" data-verdict><span class="dw__verdict-k">' + esc(vk) + '</span><span class="dw__verdict-v">' + esc(vv) + '</span></div>';

      /* 어디서 보기 */
      h += '<div class="dw__sec"><h3 class="dw__h">어디서 보기 · 확인일 ' + esc(w.availability_verified_at || '') + '</h3>';
      var offers = w.offers.slice().sort(function (x, y) {
        var xm = state.otts.indexOf(x.ott) >= 0 ? 0 : 1, ym = state.otts.indexOf(y.ott) >= 0 ? 0 : 1;
        return xm - ym;
      });
      if (offers.length) {
        offers.forEach(function (o) {
          h += '<div class="dw__offer"><div><span class="dw__offer-ott">' + esc(OTT_NAME[o.ott] || o.ott) + '</span>' +
            '<span class="dw__offer-kind">' + esc(o.kind_label) + (o.note ? ' · ' + esc(o.note) : '') + '</span></div>' +
            '<a class="play" href="' + esc(o.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[o.ott] || o.ott) + '에서 찾기') + '</a></div>';
        });
      } else {
        h += '<p class="dw__none"><b>국내 OTT 제공 정보가 확인되지 않았습니다</b> · 확인일 ' + esc(w.availability_verified_at || '') + '. ' +
          (w.availability_source === 'sample' ? '샘플 데이터라 실제로는 제공 중일 수 있습니다. ' : '') +
          'GenRank.com에서 이 작품이 어떤 질문에 어떻게 답해졌는지 볼 수 있습니다.</p>';
      }
      h += '</div>';

      h += privateVoteLine(cat, w);

      /* 출처 */
      h += '<div class="dw__sec"><h3 class="dw__h">출처 · ' + esc(ds.meta.week_label) + ' (' + esc(ds.meta.edition_date) + ' 에디션, 방법론 ' + esc(ds.meta.methodology_version) + ')</h3>' +
        '<div class="dw__src">' +
          '<a href="' + esc(w.genrank_url) + '" target="_blank" rel="noopener">GenRank.com 「' + esc(w.title) + '」 엔티티<small>이 작품이 언급된 질문·답변·순위 기록</small></a>' +
          '<a href="' + esc(p.genrank_url) + '" target="_blank" rel="noopener">GenRank.com 「' + esc(p.category_label) + '」 카테고리 순위<small>질문 ' + esc(cat && cat.question_count || '') + '개 합산 · 이번 주 전체 순위</small></a>' +
          (cat && cat.questions ? '<a href="q/' + esc(cat.key) + '/index.html">이 카테고리 질문 ' + cat.questions.length + '개 — 질문마다 1위가 달라진 기록</a>' : '') +
        '</div></div>';

      h += '<div class="dw__more">' +
        '<a class="btn" href="w/' + esc(w.id) + '/index.html">이 작품 페이지 열기</a>' +
        '<a class="btn" href="ott/' + esc(state.otts[0] || 'netflix') + '/index.html">OTT별 페이지 보기</a>' +
      '</div>';

      h += '<div class="dw__foot"><span>출처: <b>GenRank.com</b> · ' + esc(ds.meta.week_label) + '</span><span>AI가 추천한 순위는 품질·판매 순위가 아닙니다</span></div>';
      return h;
    }

    /* 열려 있는 동안 뒤쪽 화면은 선택·포커스가 닿지 않게(inert) 묶어 둔다 */
    var bgNodes = null;
    function setBackgroundInert(on) {
      if (!bgNodes) {
        bgNodes = $$('body > *').filter(function (el) {
          return el !== drawer && el !== scrim && el.tagName !== 'SCRIPT' && el.tagName !== 'NOSCRIPT';
        });
      }
      bgNodes.forEach(function (el) {
        try { el.inert = on; } catch (e) {}
        if (on) el.setAttribute('aria-hidden', 'true');
        else el.removeAttribute('aria-hidden');
      });
    }
    function focusables(root) {
      return $$('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])', root).filter(function (el) {
        return !el.hidden && (el.offsetWidth || el.offsetHeight || el.getClientRects().length);
      });
    }
    function openDrawer(id) {
      var w = workById[id];
      if (!w) return;
      lastFocus = document.activeElement;
      drawerBody.innerHTML = drawerHTML(w);
      drawer.hidden = false;
      scrim.hidden = false;
      document.body.style.overflow = 'hidden';
      setBackgroundInert(true);
      var closeBtn = $('#drawerClose');
      if (closeBtn) closeBtn.focus();
    }
    function closeDrawer() {
      if (drawer.hidden) return;
      drawer.hidden = true;
      scrim.hidden = true;
      document.body.style.overflow = '';
      setBackgroundInert(false);
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }
    document.addEventListener('click', function (e) {
      var opener = e.target.closest('[data-open]');
      if (opener) { e.preventDefault(); openDrawer(opener.getAttribute('data-open')); return; }
      if (e.target.closest('#drawerClose')) { closeDrawer(); return; }
      if (e.target === scrim) { closeDrawer(); return; }
      var inner = e.target.closest('[data-drawer-open]');
      if (inner) { openDrawer(inner.getAttribute('data-drawer-open')); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { closeDrawer(); return; }
      if (drawer.hidden || e.key !== 'Tab') return;
      /* 포커스 가둠: 서랍 안에서만 Tab 이 돈다 */
      var f = focusables(drawer);
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      var inside = drawer.contains(document.activeElement);
      if (e.shiftKey) {
        if (!inside || document.activeElement === first) { e.preventDefault(); last.focus(); }
      } else if (!inside || document.activeElement === last) {
        e.preventDefault(); first.focus();
      }
    });

    render();
    ensureCardFonts().then(function () { renderShare(); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    initCopyUrl();
    initHome();
    initHeat();
    initQBoard();
  });
})();
