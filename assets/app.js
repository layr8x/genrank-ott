/* 《1위인데, 못 봅니다》 — app.js (리얼 멀티플렉스 예매 보드)
   - 모든 페이지: 극장 모드(다크) 토글 · 6곳 표심 히트맵 · 질문별 1위 역전 보드 · 링크 복사
   - 홈: 내 OTT 선택(localStorage) · 9석 미니 좌석표(좌석=1위 1편, 누르면 상세 서랍) · 현황판 숫자/비율 막대
         상태/분야/범위 필터 · 상영시간표 행 · 서랍(모달) · OTT 1곳 더 구독 계산기
         내 성적표 입장권 PNG(1080×1350, Pretendard 단일) + 문구 복사 + 네이티브 공유 */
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

  /* ── 극장 모드 (다크) — 기본은 화이트 예매 앱, 켜면 상영관 안 어둠 ── */
  function applyTheme(t) {
    if (t === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    var btn = $('#themeToggle');
    if (btn) btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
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

  var SVG_PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M2 1l9 5-9 5z"/></svg>';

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

  /* ── 성적표 입장권 캔버스 (1080×1350, Pretendard 단일 · 멀티플렉스 티켓) ── */
  var CARD = {
    W: 1080, H: 1350,
    BG: '#EDEFF3', CARD: '#FFFFFF', INK: '#111318', INK2: '#2B303B', MUTED: '#555B66', FAINT: '#6B7280',
    LINE: '#E5E7EB', LINE2: '#D1D5DB', RED: '#DC2626', OK: '#0F766E', OFF: '#E5E7EB', OFFINK: '#6B7280',
    SOFT: '#F4F5F7', MUTEG: '#9CA3AF'
  };
  var F = '"Pretendard", "Apple SD Gothic Neo", sans-serif';
  var cardFontsPromise = null;

  function ensureCardFonts() {
    if (cardFontsPromise) return cardFontsPromise;
    if (!document.fonts || !document.fonts.load) { cardFontsPromise = Promise.resolve(); return cardFontsPromise; }
    var specs = ['400 24px ' + F, '500 24px ' + F, '600 24px ' + F, '700 24px ' + F, '800 24px ' + F];
    var jobs = specs.map(function (sp) {
      try { return document.fonts.load(sp, '가나다 ABC 123 못 봄').catch(function () {}); }
      catch (e) { return Promise.resolve(); }
    });
    cardFontsPromise = Promise.all(jobs).then(function () {
      return document.fonts.ready ? document.fonts.ready.catch(function () {}) : null;
    }).catch(function () {});
    return cardFontsPromise;
  }

  function rrect(ctx, x, y, w, h, r) {
    var rr = Array.isArray(r) ? r : [r, r, r, r];
    ctx.beginPath();
    ctx.moveTo(x + rr[0], y);
    ctx.lineTo(x + w - rr[1], y);
    ctx.arcTo(x + w, y, x + w, y + rr[1], rr[1]);
    ctx.lineTo(x + w, y + h - rr[2]);
    ctx.arcTo(x + w, y + h, x + w - rr[2], y + h, rr[2]);
    ctx.lineTo(x + rr[3], y + h);
    ctx.arcTo(x, y + h, x, y + h - rr[3], rr[3]);
    ctx.lineTo(x, y + rr[0]);
    ctx.arcTo(x, y, x + rr[0], y, rr[0]);
    ctx.closePath();
  }

  function fitText(ctx, text, weight, size, minSize, maxW) {
    var s = size;
    while (s > minSize && ctx.measureText(text).width > maxW) s -= 1;
    ctx.font = weight + ' ' + s + 'px ' + F;
    if (ctx.measureText(text).width <= maxW) return text;
    var t = text;
    while (t.length > 1 && ctx.measureText(t + '…').width > maxW) t = t.slice(0, -1);
    return t + '…';
  }

  function drawCardBarcode(ctx, x, y, w, h, seed, color) {
    var hsh = 2166136261;
    for (var i = 0; i < seed.length; i++) { hsh ^= seed.charCodeAt(i); hsh = (hsh * 16777619) >>> 0; }
    ctx.fillStyle = color;
    var cx = x;
    while (cx < x + w) {
      hsh = (hsh * 1664525 + 1013904223) >>> 0;
      var bw = 2 + (hsh % 5);
      var gap = 2 + ((hsh >>> 8) % 4);
      if (cx + bw > x + w) break;
      ctx.fillRect(cx, y, bw, h);
      cx += bw + gap;
    }
  }

  function drawShareCard(canvas, m) {
    var W = CARD.W, H = CARD.H;
    var c = canvas.getContext('2d');
    if (!c) return;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = 1;
    c.textBaseline = 'alphabetic';
    c.textAlign = 'left';

    /* 바깥 쿨그레이 + 흰 입장권 카드 */
    c.fillStyle = CARD.BG;
    c.fillRect(0, 0, W, H);
    var X = 36, Y = 36, CW = W - 72, CH = H - 72, RAD = 36;
    c.fillStyle = CARD.CARD;
    rrect(c, X, Y, CW, CH, RAD);
    c.fill();

    /* 상단 짙은 띠 (SCREEN 01 · 2026-53주 · 브랜드) */
    var HH = 152;
    c.save();
    rrect(c, X, Y, CW, CH, RAD);
    c.clip();
    c.fillStyle = CARD.INK;
    c.fillRect(X, Y, CW, HH);
    c.fillStyle = CARD.RED;
    c.fillRect(X, Y, CW, 10);
    c.restore();

    var PX = X + 48, PXR = X + CW - 48;
    /* SCREEN 01 알약 */
    c.font = '800 21px ' + F;
    var sw = c.measureText('SCREEN 01').width + 30;
    c.fillStyle = CARD.RED;
    rrect(c, PX, Y + 32, sw, 40, 10);
    c.fill();
    c.fillStyle = '#FFFFFF';
    c.textBaseline = 'middle';
    c.fillText('SCREEN 01', PX + 15, Y + 53);
    c.textBaseline = 'alphabetic';
    c.font = '600 21px ' + F;
    c.fillStyle = CARD.MUTEG;
    c.fillText(m.week + ' · GenRank.com', PX + sw + 14, Y + 60);
    c.textAlign = 'right';
    c.font = '800 25px ' + F;
    c.fillStyle = '#FFFFFF';
    c.fillText('1위인데, 못 봅니다', PXR, Y + 60);

    /* 내 OTT 범위 + 요약 */
    c.textAlign = 'left';
    c.font = '800 30px ' + F;
    c.fillStyle = '#FFFFFF';
    var scopeTxt = fitText(c, m.headlineScope, '800', 30, 20, 560);
    c.fillText(scopeTxt, PX, Y + 122);
    c.textAlign = 'right';
    c.font = '600 20px ' + F;
    c.fillStyle = '#CBD5E1';
    c.fillText('볼 수 있음 ' + m.watch + ' · 무료 ' + m.free + ' · 못 봄 ' + m.miss, PXR, Y + 120);

    /* 헤드라인 + 대형 숫자 */
    var top = Y + HH + 68;
    c.textAlign = 'left';
    c.font = '600 27px ' + F;
    c.fillStyle = CARD.MUTED;
    c.fillText('AI 6곳이 1위로 뽑은 ' + m.total + '편 중', PX, top);

    c.font = '800 168px ' + F;
    var numStr = String(m.miss);
    var nw = c.measureText(numStr).width;
    c.fillStyle = m.miss > 0 ? CARD.RED : CARD.OK;
    c.fillText(numStr, PX - 6, top + 158);
    c.font = '800 62px ' + F;
    c.fillStyle = CARD.INK;
    c.fillText('편 못 봄', PX + nw + 10, top + 104);
    c.font = '600 25px ' + F;
    c.fillStyle = CARD.MUTED;
    c.fillText('볼 수 있음 ' + m.watch + '편' + (m.free ? ' · 무료 ' + m.free + '편' : ''), PX + nw + 14, top + 148);

    /* 9석 미니 좌석표 (SCREEN 아래 3×3) */
    var sy0 = top + 196;
    c.font = '800 22px ' + F;
    c.fillStyle = CARD.INK;
    c.fillText('좌석표', PX, sy0);
    c.font = '500 19px ' + F;
    c.fillStyle = CARD.MUTED;
    c.fillText('9석 · 좌석 1개 = 1위 1편', PX + 70, sy0);
    /* 범례 (오른쪽) */
    var lx = PXR;
    var leg = [['못 봄', CARD.OFF], ['무료', CARD.RED], ['볼 수 있음', CARD.OK]];
    c.font = '600 19px ' + F;
    leg.forEach(function (it) {
      var tw = c.measureText(it[0]).width;
      lx -= tw;
      c.fillStyle = CARD.MUTED;
      c.fillText(it[0], lx, sy0);
      lx -= 26;
      c.fillStyle = it[1];
      rrect(c, lx, sy0 - 17, 18, 18, 5);
      c.fill();
      lx -= 22;
    });

    var gridW = CW - 96, gap = 12, cellW = (gridW - 2 * gap) / 3, cellH = 48;
    var gy0 = sy0 + 14;
    for (var i = 0; i < 9; i++) {
      var r = Math.floor(i / 3), col = i % 3;
      var sx = PX + col * (cellW + gap), sy = gy0 + r * (cellH + gap);
      var st = m.seats[i];
      c.fillStyle = st === 'on' ? CARD.OK : (st === 'free' ? CARD.RED : CARD.OFF);
      rrect(c, sx, sy, cellW, cellH, 12);
      c.fill();
      c.font = '800 22px ' + F;
      c.fillStyle = st === 'off' ? CARD.OFFINK : '#FFFFFF';
      c.textBaseline = 'middle';
      c.fillText(String(i + 1), sx + 16, sy + cellH / 2 + 1);
      var tag = ['A', 'B', 'C'][r] + (col + 1);
      c.textAlign = 'right';
      c.font = '700 16px ' + F;
      c.fillStyle = st === 'off' ? CARD.OFFINK : 'rgba(255,255,255,.82)';
      c.fillText(tag, sx + cellW - 14, sy + cellH / 2 + 1);
      c.textAlign = 'left';
      c.textBaseline = 'alphabetic';
    }
    var listY = gy0 + 3 * cellH + 2 * gap + 30;

    /* 9편 상영 목록 (좌석 순서 그대로) */
    var rowH = 41;
    m.rows.forEach(function (rw, ri) {
      var y = listY + ri * rowH;
      if (ri > 0) {
        c.fillStyle = CARD.LINE;
        c.fillRect(PX, y - 1, gridW, 1);
      }
      var col = rw.cls === 'on' ? CARD.OK : (rw.cls === 'free' ? CARD.RED : CARD.OFF);
      c.fillStyle = col;
      rrect(c, PX, y + rowH / 2 - 8, 16, 16, 5);
      c.fill();
      /* 좌석 번호 */
      c.font = '700 17px ' + F;
      c.fillStyle = CARD.FAINT;
      c.fillText(String(ri + 1), PX + 26, y + rowH / 2 + 7);
      /* 제목 */
      var tCol = rw.cls === 'off' ? CARD.MUTED : CARD.INK;
      var title = fitText(c, rw.title, '700', 22, 15, gridW - 360);
      c.fillStyle = tCol;
      c.fillText(title, PX + 56, y + rowH / 2 + 8);
      /* 오른쪽 — 상태 + 위치 */
      c.textAlign = 'right';
      c.font = '600 18px ' + F;
      c.fillStyle = rw.cls === 'on' ? CARD.OK : (rw.cls === 'free' ? CARD.RED : CARD.MUTED);
      var meta = fitText(c, rw.stamp + ' · ' + rw.where, '600', 18, 13, 260);
      c.fillText(meta, PXR, y + rowH / 2 + 7);
      c.textAlign = 'left';
    });
    var afterList = listY + 9 * rowH;

    /* 절취선 */
    c.save();
    c.strokeStyle = CARD.LINE2;
    c.lineWidth = 2;
    c.setLineDash([10, 8]);
    c.beginPath();
    c.moveTo(PX, afterList + 22);
    c.lineTo(PXR, afterList + 22);
    c.stroke();
    c.restore();

    /* 푸터 — 출처 · 주소 · 바코드 · 고지 */
    var fy = afterList + 76;
    c.fillStyle = CARD.RED;
    rrect(c, PX, fy - 26, 14, 14, 4);
    c.fill();
    c.font = '800 32px ' + F;
    c.fillStyle = CARD.INK;
    c.fillText('출처: GenRank.com', PX + 24, fy - 10);
    c.textAlign = 'right';
    c.font = '600 21px ' + F;
    c.fillStyle = CARD.MUTED;
    c.fillText(m.url, PXR, fy - 12);
    c.textAlign = 'left';
    c.font = '500 19px ' + F;
    c.fillStyle = CARD.FAINT;
    c.fillText('GenRank.com 한국어 지수 ' + m.week + ' · 방법론 ' + m.method + ' · AI 추천 1위는 품질·판매 순위가 아님', PX, fy + 26);

    drawCardBarcode(c, PX, fy + 52, gridW, 46, m.slug + ':' + m.miss, CARD.INK);

    c.font = '400 16px ' + F;
    c.fillStyle = CARD.FAINT;
    c.fillText(fitText(c, m.fine, '400', 16, 11, gridW), PX, fy + 132);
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
    var workById = {};
    ds.works.forEach(function (w, i) { w._i = i; workById[w.id] = w; });
    var catByKey = {};
    ds.categories.forEach(function (c, i) { c._i = i; catByKey[c.key] = c; });
    var top1 = ds.top1_ids.map(function (id) { return workById[id]; }).filter(Boolean);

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
    function selectedNames() { return state.otts.map(function (k) { return OTT_NAME[k]; }); }

    function ottNames(list) {
      var seen = {};
      return list.map(function (o) { return OTT_NAME[o.ott] || o.ott; }).filter(function (n) {
        if (seen[n]) return false; seen[n] = true; return true;
      });
    }

    /* 세 가지 좌석 상태 — on(내 OTT에서 볼 수 있음) / free(무료 공개) / off(못 봄). 서로 배타적이라 9석 = on+free+off */
    function stateOf(w) {
      var offers = ottOffers(w), free = freeOffers(w);
      if (!state.none) {
        if (state.otts.length === 0) {
          if (offers.length) return 'on';
        } else if (offers.some(function (o) { return state.otts.indexOf(o.ott) >= 0; })) {
          return 'on';
        }
      }
      if (free.length) return 'free';
      return 'off';
    }

    function info(w) {
      var cls = stateOf(w);
      var offers = ottOffers(w), free = freeOffers(w);
      if (cls === 'on') {
        var matched = state.otts.length
          ? offers.filter(function (o) { return state.otts.indexOf(o.ott) >= 0; })
          : offers;
        return { cls: 'on', label: '볼 수 있음', where: ottNames(matched).join(' · '), matched: matched };
      }
      if (cls === 'free') return { cls: 'free', label: '무료', where: ottNames(free).join(' · '), matched: free };
      var where;
      if (offers.length) {
        var sel = selectedNames();
        var other = ottNames(offers).filter(function (n) { return sel.indexOf(n) < 0; });
        where = other.length ? (other.join(' · ') + '에 있음') : ottNames(offers).join(' · ');
      } else if (w.availability_checked === false) {
        return { cls: 'off', label: '확인 안 됨', where: 'TMDB에서 작품을 찾지 못함', matched: [] };
      } else {
        where = '국내 OTT 없음';
      }
      return { cls: 'off', label: '못 봄', where: where, matched: [] };
    }

    function scopeWorks() { return state.scope === 'top1' ? top1 : ds.works; }
    function inGroup(w) { return state.group === 'all' || primaryApp(w).group === state.group; }
    function inStatus(w, status) {
      if (status === 'all') return true;
      if (status === 'watch') return stateOf(w) === 'on';
      if (status === 'miss') return stateOf(w) === 'off';
      if (status === 'free') return stateOf(w) === 'free';
      return true;
    }

    function stateHTML(w) {
      var i = info(w);
      return '<p class="state state--' + i.cls + '" data-state><i aria-hidden="true"></i><b>' + esc(i.label) + '</b><span>' + esc(i.where) + '</span></p>';
    }

    function actionsHTML(w) {
      var i = info(w);
      var html = '';
      if (i.cls === 'on' && i.matched.length) {
        var o = i.matched[0];
        html += '<a class="btnwatch" href="' + esc(o.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[o.ott] || o.ott) + ' · 바로 보기') + '</a>';
      } else if (i.cls === 'free' && i.matched.length) {
        var f = i.matched[0];
        html += '<a class="btnwatch btnwatch--free" href="' + esc(f.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[f.ott] || f.ott) + ' · 바로 보기') + '</a>';
      } else {
        html += '<span class="btnwatch btnwatch--off" aria-disabled="true">상영 없음</span>';
      }
      html += '<button class="more" type="button" data-open="' + esc(w.id) + '" aria-haspopup="dialog" aria-controls="drawer" aria-label="' + esc(w.title) + ' 어디서 보는지 자세히">어디서 보기</button>';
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
      return '<span class="agree" title="' + esc(labels.join(' · ')) + '">' +
        '<span class="agree__lbl">AI 6곳 합의</span>' +
        '<span class="agree__bars" aria-hidden="true">' + cells.join('') + '</span>' +
        '<span class="agree__txt"><b>' + mentioned + '</b>/' + row.counts.length + '곳 추천</span></span>';
    }

    function ticketHTML(w) {
      var p = primaryApp(w);
      var cls = stateOf(w);
      var rest = p.rank > 1;
      var moved = (p.previous_rank && p.previous_rank !== p.rank)
        ? '<span class="show__up">지난주 ' + p.previous_rank + '위에서 ' + p.rank + '위</span>'
        : '';
      var extra = '';
      if (w.year) extra += '<span>' + esc(w.year) + '</span>';
      if (w.note) extra += '<span>' + esc(w.note) + '</span>';
      return '' +
        '<li class="show show--' + cls + (rest ? ' show--rest' : '') + '" data-work="' + esc(w.id) + '" data-rank="' + p.rank + '" data-group="' + esc(p.group) + '">' +
          '<span class="badge' + (rest ? ' badge--rest' : '') + '" aria-hidden="true"><b>' + p.rank + '</b>위</span>' +
          '<div class="show__main">' +
            '<p class="show__meta">' +
              '<a class="show__cat" href="c/' + esc(p.category) + '/index.html">' + esc(p.category_label) + '</a>' +
              '<span>점수 ' + p.score.toFixed(1) + '</span>' + moved +
            '</p>' +
            '<h3 class="show__title"><a href="w/' + esc(w.id) + '/index.html">' + esc(w.title) + '</a></h3>' +
            '<p class="show__sub">' + extra + votesHTML(w) + '</p>' +
          '</div>' +
          '<div class="show__side">' + stateHTML(w) +
            '<div class="show__acts">' + actionsHTML(w) + '</div>' +
          '</div>' +
        '</li>';
    }

    function visibleWorks() {
      var list = scopeWorks().filter(function (w) { return inGroup(w) && inStatus(w, state.status); });
      list.sort(function (a, b) {
        var pa = primaryApp(a), pb = primaryApp(b);
        if (state.otts.length || state.none) {
          var ord = { on: 0, free: 1, off: 2 };
          var oa = ord[stateOf(a)], ob = ord[stateOf(b)];
          if (oa !== ob) return oa - ob;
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
    function countsNow() {
      return {
        watch: parseInt(($('#cntWatch') || {}).textContent, 10) || 0,
        free: parseInt(($('#cntFree') || {}).textContent, 10) || 0,
        miss: parseInt(($('#cntMiss') || {}).textContent, 10) || 0
      };
    }
    function describeState() {
      var n = countsNow();
      var cnt = $('#listCount') ? $('#listCount').textContent : '';
      var tail = cnt ? ' 목록에 ' + cnt + ' 보임.' : '';
      if (state.none) return '구독 없음으로 선택했습니다. 무료로 볼 수 있는 1위 ' + n.free + '편, 못 봄 ' + n.miss + '편.' + tail;
      var names = selectedNames();
      if (!names.length) return 'OTT 선택을 비웠습니다. 국내 OTT 전체 기준 볼 수 있음 ' + n.watch + '편, 무료 ' + n.free + '편, 못 봄 ' + n.miss + '편.' + tail;
      return names.join(', ') + ' 선택. 1위 ' + (n.watch + n.free + n.miss) + '편 가운데 볼 수 있음 ' + n.watch + '편, 무료 ' + n.free + '편, 못 봄 ' + n.miss + '편.' + tail;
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
    function setBar(sel, val) {
      var el = $(sel);
      if (!el) return;
      el.style.display = val > 0 ? '' : 'none';
      el.style.flexGrow = String(Math.max(val, 0));
    }

    /* 9석 좌석표 — 좌석마다 상태 색 + 스크린리더용 라벨 갱신 */
    function updateSeats() {
      $$('.seat[data-seat]').forEach(function (btn) {
        var w = workById[btn.getAttribute('data-seat')];
        if (!w) return;
        var i = info(w);
        btn.classList.remove('seat--on', 'seat--free', 'seat--off');
        btn.classList.add('seat--' + i.cls);
        var codeEl = $('.seat__code', btn);
        var code = codeEl ? codeEl.textContent : '';
        btn.setAttribute('aria-label', code + ' 좌석 · ' + w.title + ' · ' + primaryApp(w).category_label + ' 1위 · ' + i.label + ' · ' + i.where);
      });
    }

    function updateBoard() {
      var names = selectedNames();
      var scopeLine;
      if (state.none) scopeLine = '구독 없음 — 무료로 볼 수 있는 것만';
      else if (!names.length) scopeLine = 'OTT를 아직 고르지 않음 — 국내 OTT 전체 기준';
      else scopeLine = '선택: ' + names.join(' · ');
      $('#boardScope').textContent = scopeLine;

      var watch = 0, free = 0, miss = 0;
      top1.forEach(function (w) {
        var c = stateOf(w);
        if (c === 'on') watch++; else if (c === 'free') free++; else miss++;
      });
      setFigure('#cntWatch', watch);
      setFigure('#cntMiss', miss);
      setFigure('#cntFree', free);
      setBar('#barOn', watch);
      setBar('#barFree', free);
      setBar('#barOff', miss);

      var line;
      if (state.none) {
        var namesFree = top1.filter(function (w) { return stateOf(w) === 'free'; }).map(function (w) { return '「' + w.title + '」'; });
        line = free
          ? '구독 없이 무료로 볼 수 있는 1위 <strong>' + free + '편</strong> — ' + esc(namesFree.join(', ')) + '.'
          : '구독 없이 무료로 볼 수 있는 1위가 없습니다.';
      } else if (!names.length) {
        line = 'OTT를 하나 고르면 내 기준으로 바로 다시 셉니다. 아래 <strong>' + ds.stats.top1_count + '편</strong>의 국내 제공 현황을 먼저 보여 드립니다.';
      } else {
        line = '<strong>' + esc(names.join(' · ')) + '</strong>에서 바로 볼 수 있는 1위 <strong>' + watch + '편</strong>' +
          (free ? ' · 무료 <strong>' + free + '편</strong>' : '') +
          (miss ? ' · 못 보는 1위 <strong>' + miss + '편</strong>.' : ' · 이번 주 1위를 전부 볼 수 있습니다.');
      }
      $('#boardLine').innerHTML = line;

      var heroOtt = state.none ? '내 OTT' : (names.length === 1 ? names[0] : '내 OTT');
      $('#heroOtt').textContent = heroOtt;
    }

    function updateTabs() {
      var base = scopeWorks().filter(inGroup);
      var counts = { all: base.length, watch: 0, miss: 0, free: 0 };
      base.forEach(function (w) {
        var c = stateOf(w);
        if (c === 'on') counts.watch++; else if (c === 'free') counts.free++; else counts.miss++;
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

    /* ── OTT 한계가치 계산기: "1곳 더 구독하면" ── */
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

    /* ── 내 성적표(입장권) ─────────────────────── */
    var shareEl = $('#sharecard');
    var SITE_URL = shareEl ? (shareEl.getAttribute('data-site-url') || '') : '';

    function cardModel() {
      var label, slug, headlineScope;
      if (state.none) { label = '구독 없음'; slug = 'none'; headlineScope = '내 OTT: 구독 없음'; }
      else if (!state.otts.length) { label = 'OTT 미선택'; slug = 'all'; headlineScope = '국내 OTT 전체 기준'; }
      else { label = selectedNames().join(' + '); slug = state.otts.join('-'); headlineScope = '내 OTT: ' + label; }
      var rows = top1.map(function (w) {
        var p = primaryApp(w), i = info(w);
        return { id: w.id, title: w.title, cat: catShort(p.category_label), rank: p.rank, cls: i.cls, stamp: i.label, where: i.where };
      });
      var seats = top1.map(function (w) { return stateOf(w); });
      var watch = 0, free = 0, miss = 0;
      rows.forEach(function (r) { if (r.cls === 'on') watch++; else if (r.cls === 'free') free++; else miss++; });
      var sample = ds.meta.availability_source === 'sample';
      return {
        label: label, slug: slug, headlineScope: headlineScope,
        rows: rows, seats: seats, watch: watch, free: free, miss: miss, total: rows.length,
        week: ds.meta.week_label, edition: ds.meta.edition_date, method: ds.meta.methodology_version,
        url: SITE_URL, sample: sample,
        fine: 'GenRank.com ' + ds.meta.week_label + ' 실측 순위 · OTT 제공 정보는 ' + (sample ? '샘플(가상)' : 'TMDB 실측') + ' · 출처 표시 조건 이용'
      };
    }

    function cardLineHTML(m) {
      var head = '<span class="share__scope">' + esc(m.headlineScope) + '</span> AI 6곳이 1위로 뽑은 ' + m.total + '편 중 <strong>' + m.miss + '편 못 봄</strong>';
      var tail = ' · 볼 수 있음 ' + m.watch + '편' + (m.free ? ' · 무료 ' + m.free + '편' : '');
      if (!state.none && !state.otts.length) {
        return head + tail + ' — OTT를 고르면 「내 OTT: 넷플릭스」처럼 그림과 문구가 바로 바뀝니다.';
      }
      return head + tail;
    }

    function cardCopyText(m) {
      var lines = [];
      lines.push(m.headlineScope);
      lines.push('AI 6곳이 1위로 뽑은 ' + m.total + '편 중 ' + m.miss + '편 못 봄 (볼 수 있음 ' + m.watch + '편, 무료 ' + m.free + '편)');
      var groups = [['볼 수 있음', 'on'], ['무료', 'free'], ['못 봄', 'off']];
      groups.forEach(function (g) {
        var rs = m.rows.filter(function (r) { return r.cls === g[1]; });
        if (!rs.length) return;
        lines.push('');
        lines.push(g[0] + ' (' + rs.length + ')');
        rs.forEach(function (r) { lines.push('- ' + r.title + ' · ' + r.cat + ' ' + r.rank + '위 · ' + r.where); });
      });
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
      setShareStatus('성적표 입장권을 만드는 중…');
      var btn = $('#shareSave');
      if (btn) btn.setAttribute('aria-busy', 'true');
      var m = cardModel();
      var name = 'genrank-ott-ticket-' + m.slug + '.png';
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
          setShareStatus('성적표 입장권을 저장했습니다 — ' + name + ' (1080×1350 PNG)');
        }
        if (canvas.toBlob) canvas.toBlob(saveBlob, 'image/png');
        else {
          var a2 = document.createElement('a');
          a2.href = canvas.toDataURL('image/png'); a2.download = name;
          document.body.appendChild(a2); a2.click(); document.body.removeChild(a2);
          release();
          setShareStatus('성적표 입장권을 저장했습니다 — ' + name);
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
              var file = blob ? new File([blob], 'genrank-ott-ticket-' + m.slug + '.png', { type: 'image/png' }) : null;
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
      updateSeats();
      var list = visibleWorks();
      var ol = $('#tickets');
      ol.innerHTML = list.map(ticketHTML).join('');
      ol.classList.remove('is-fresh');
      void ol.offsetWidth;
      ol.classList.add('is-fresh');

      var scopeLabel = state.scope === 'top1' ? '이번 주 1위' : '1~5위';
      $('#listTitle').innerHTML = esc(scopeLabel) + ' <span class="sec__count" id="listCount">' + list.length + '편</span>';

      var empty = $('#empty');
      if (list.length === 0) {
        empty.hidden = false;
        var names = selectedNames();
        var title, txt;
        if (state.otts.length && state.status === 'watch') {
          title = names.join(' · ') + '에서는 이 조건의 1위를 지금 볼 수 없습니다';
          txt = 'OTT를 바꾸거나 범위를 넓혀 보세요.';
        } else if (state.otts.length && state.status === 'miss') {
          title = names.join(' · ') + '에서 못 보는 1위가 없습니다';
          txt = '고른 OTT만으로 이번 주 1위를 모두 볼 수 있습니다.';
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
        if (fb.items.length) acts += '<button class="btn btn--primary" type="button" data-act="scope-all">1~5위 ' + fb.items.length + '편 보기</button>';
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

    /* ── 좌석표: 좌석을 누르면 그 작품 상세 서랍이 열린다 ── */
    var seatmap = $('#seatmap');
    if (seatmap) {
      seatmap.addEventListener('click', function (e) {
        var seat = e.target.closest('.seat[data-seat]');
        if (!seat) return;
        openDrawer(seat.getAttribute('data-seat'));
      });
    }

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
      var SHORT = { chatgpt: 'ChatGPT', naver_briefing: '네이버 브리핑', claude: 'Claude', gemini: 'Gemini', google_aio: '구글 개요', naver_tab: '네이버 AI탭' };
      var head = order.map(function (k) {
        var p = services[k] || { service: k, model: '' };
        return '<th scope="col">' + esc(SHORT[k] || p.service) + '<span>' + esc(p.model) + '</span></th>';
      }).join('');
      var max = Math.max.apply(null, row.counts);
      var tds = order.map(function (k, i) {
        var c = row.counts[i];
        if (c === 0) return '<td class="zero">0</td>';
        var alpha = 0.12 + 0.72 * (c / (max || 1));
        var clr = alpha >= 0.5 ? 'var(--heat-deep-ink)' : 'var(--ink)';
        return '<td class="hot" style="background:rgba(var(--heat-rgb),' + alpha.toFixed(2) + ');color:' + clr + '">' + c + '</td>';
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
      var i = info(w);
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
      var vcls = i.cls, vk, vv;
      if (i.cls === 'on') { vk = '볼 수 있습니다'; vv = i.where + '에서 지금 볼 수 있습니다'; }
      else if (i.cls === 'free') { vk = '무료로 볼 수 있습니다'; vv = i.where + '에서 무료 공개 중' + (ottOffers(w).length === 0 ? ' (OTT 아님)' : ''); }
      else {
        vk = '볼 수 없습니다';
        var oo = ottOffers(w);
        if (oo.length) {
          var other = ottNames(oo).filter(function (n) { return selectedNames().indexOf(n) < 0; });
          vv = state.none
            ? ('구독 없이 볼 수 없고, ' + ottNames(oo).join(' · ') + '에 있습니다')
            : (other.length ? ('내 OTT에는 없고, ' + other.join(' · ') + '에 있습니다') : (ottNames(oo).join(' · ') + '에 있습니다'));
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
          var isFree = o.kind === 'free' || o.kind === 'ads';
          h += '<div class="dw__offer"><div><span class="dw__offer-ott">' + esc(OTT_NAME[o.ott] || o.ott) + '</span>' +
            '<span class="dw__offer-kind">' + esc(o.kind_label) + (o.note ? ' · ' + esc(o.note) : '') + '</span></div>' +
            '<a class="play' + (isFree ? ' play--free' : '') + '" href="' + esc(o.url) + '" target="_blank" rel="noopener">' + SVG_PLAY + esc((OTT_NAME[o.ott] || o.ott) + ' · 바로 보기') + '</a></div>';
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
