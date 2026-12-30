/* 《1위인데, 못 봅니다》 — app.js (MUBI · Letterboxd dark cinema)
   - 모든 페이지: 포스터 지연 로드/실패 폴백 · 6곳 표심 히트맵 · 질문별 1위 역전 보드 · 링크 복사
   - 홈: 내 OTT 선택(localStorage) · 2:3 포스터 그리드(1위 9편 · 1~5위 44편)
         선택한 OTT 에서 못 보는 포스터는 흑백·저조도 + "내 OTT에 없음"
         상태/분야/범위 필터 · 상세 드로어(다이얼로그) · OTT 1곳 더 구독 계산기
         공유 이미지 PNG(1080×1350, Pretendard) + 문구 복사 + 네이티브 공유 */
(function () {
  'use strict';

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

  /* ── 포스터 이미지 폴백: 로드 실패 시 깨진 아이콘 대신 타이포그래피 프레임 ── */
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (t && t.tagName === 'IMG' && t.classList && t.classList.contains('card__img')) {
      var card = t.closest('.card');
      if (card) card.classList.add('card--imgfail');
    }
  }, true);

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

  /* ── 공유 이미지 캔버스 (1080×1350, 다크 시네마 포스터 리스트) ── */
  var CARD = {
    W: 1080, H: 1350,
    BG: '#0D0E10', SURFACE: '#14161A', POPOVER: '#1B1E24', INK: '#F5F5F4', INK2: '#B0B5BB',
    MUTED: '#8A8F98', DIM: '#52565E', LINE: '#26292E', LINE2: '#3A3E45', OK: '#4ADE80'
  };
  var F = '"Pretendard", "Apple SD Gothic Neo", sans-serif';
  var cardFontsPromise = null;
  function fnt(weight, size) { return weight + ' ' + size + 'px ' + F; }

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
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function fitText(ctx, text, weight, size, minSize, maxW) {
    var s = size;
    ctx.font = fnt(weight, s);
    while (s > minSize && ctx.measureText(text).width > maxW) { s -= 1; ctx.font = fnt(weight, s); }
    var w = ctx.measureText(text).width;
    if (w <= maxW) return { size: s, text: text };
    var t = text;
    while (t.length > 1 && ctx.measureText(t + '…').width > maxW) t = t.slice(0, -1);
    return { size: s, text: t + '…' };
  }

  function drawShareCard(canvas, m) {
    var ctx = canvas.getContext('2d');
    var W = CARD.W, H = CARD.H, M = 72;
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = CARD.BG; ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = CARD.LINE; ctx.lineWidth = 2;
    rrect(ctx, 28, 28, W - 56, H - 56, 18); ctx.stroke();

    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = CARD.INK; ctx.font = fnt(600, 26); ctx.textAlign = 'left';
    ctx.fillText('1위인데, 못 봅니다', M, 100);
    ctx.fillStyle = CARD.MUTED; ctx.font = fnt(500, 20); ctx.textAlign = 'right';
    ctx.fillText('GenRank.com ' + m.week, W - M, 100);
    ctx.strokeStyle = CARD.LINE; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(M, 128); ctx.lineTo(W - M, 128); ctx.stroke();

    ctx.textAlign = 'left';
    ctx.fillStyle = CARD.MUTED; ctx.font = fnt(500, 22);
    ctx.fillText(m.scope, M, 186);

    var bigN = String(m.watch), bigMax = ' / ' + m.total;
    ctx.fillStyle = CARD.INK; ctx.font = fnt(800, 118);
    var nw = ctx.measureText(bigN).width;
    ctx.fillText(bigN, M - 4, 300);
    ctx.fillStyle = CARD.MUTED; ctx.font = fnt(600, 44);
    var mw = ctx.measureText(bigMax).width;
    ctx.fillText(bigMax, M + nw + 6, 300);
    ctx.fillStyle = CARD.INK; ctx.font = fnt(600, 34);
    ctx.fillText('볼 수 있어요', M + nw + mw + 26, 298);

    ctx.fillStyle = CARD.MUTED; ctx.font = fnt(400, 22);
    var parts = [];
    if (m.free) parts.push('YouTube 무료 ' + m.free + '편');
    if (m.miss) parts.push('볼 수 없어요 ' + m.miss + '편');
    parts.push('AI 6곳이 꼽은 1위 ' + m.total + '편');
    ctx.fillText(parts.join('  ·  '), M, 348);

    var top = 402, rowH = Math.floor((H - 170 - top) / Math.max(m.rows.length, 1));
    rowH = Math.min(rowH, 88);
    m.rows.forEach(function (r, i) {
      var y = top + i * rowH;
      ctx.strokeStyle = CARD.LINE; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(M, y); ctx.lineTo(W - M, y); ctx.stroke();
      var mid = y + rowH / 2 + 1;
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.fillStyle = CARD.DIM; ctx.font = fnt(600, 20);
      ctx.fillText((i + 1 < 10 ? '0' : '') + (i + 1), M, mid);
      ctx.fillStyle = CARD.MUTED; ctx.font = fnt(500, 19);
      var cw = 140;
      ctx.fillText(r.cat, M + 44, mid);
      ctx.fillStyle = r.cls === 'off' ? CARD.DIM : CARD.INK;
      var titleW = W - M - 310 - (M + 44 + cw);
      var ft = fitText(ctx, r.title, 600, 30, 18, titleW);
      ctx.fillText(ft.text, M + 44 + cw, mid);
      ctx.textAlign = 'right';
      if (r.cls === 'off') {
        ctx.fillStyle = CARD.DIM; ctx.font = fnt(500, 20);
        ctx.fillText(r.veil || '내 OTT에 없음', W - M, mid);
      } else {
        ctx.fillStyle = r.cls === 'on' ? CARD.OK : CARD.INK2;
        ctx.beginPath(); ctx.arc(W - M - 8, mid, 5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = CARD.INK2; ctx.font = fnt(500, 21);
        var wt = fitText(ctx, r.where, 500, 21, 14, 250);
        ctx.fillText(wt.text, W - M - 24, mid);
      }
      ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    });
    var endY = top + Math.min(m.rows.length, 9) * rowH;
    ctx.strokeStyle = CARD.LINE; ctx.beginPath(); ctx.moveTo(M, endY); ctx.lineTo(W - M, endY); ctx.stroke();

    ctx.fillStyle = CARD.DIM; ctx.font = fnt(400, 17); ctx.textAlign = 'left';
    ctx.fillText('출처: GenRank.com  ·  OTT 정보: TMDB/JustWatch  ·  This product uses the TMDB API but is not endorsed or certified by TMDB.', M, H - 92);
    ctx.fillStyle = CARD.DIM; ctx.font = fnt(400, 16);
    ctx.fillText('AI가 추천한 순위는 품질·판매 순위가 아니에요', M, H - 54);
    ctx.textAlign = 'right'; ctx.fillStyle = CARD.MUTED; ctx.font = fnt(500, 18);
    ctx.fillText(m.site, W - M, H - 54);
  }

  /* ── 홈 ─────────────────────────────────────────────── */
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
    var CAT_ORDER = ds.categories.map(function (c) { return c.key; });

    var state = { otts: [], none: false, status: 'all', group: 'all', scope: 'all' };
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
    function selectedNames() { return state.otts.map(function (k) { return OTT_NAME[k]; }); }
    function hasSelection() { return state.none || state.otts.length > 0; }
    function ottNames(list) {
      var seen = {};
      return list.map(function (o) { return OTT_NAME[o.ott] || o.ott; }).filter(function (n) {
        if (seen[n]) return false; seen[n] = true; return true;
      });
    }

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
      if (w.yt_free) return 'free';
      return 'off';
    }

    function info(w) {
      var cls = stateOf(w);
      var offers = ottOffers(w), free = freeOffers(w);
      if (cls === 'on') {
        var matched = state.otts.length ? offers.filter(function (o) { return state.otts.indexOf(o.ott) >= 0; }) : offers;
        var nm = ottNames(matched).join(' · ');
        return { cls: 'on', label: '볼 수 있어요', where: nm, badge: nm, veil: '' };
      }
      if (cls === 'free') {
        if (free.length) {
          var fn = ottNames(free).join(' · ');
          return { cls: 'free', label: '무료', where: fn, badge: fn, veil: '' };
        }
        return { cls: 'free', label: 'YouTube 무료 공개', where: 'YouTube 무료 공개', badge: 'YouTube 무료 공개', veil: '' };
      }
      var veil = hasSelection() ? '내 OTT에 없음' : (w.availability_checked === false ? '시청 정보 없음' : 'OTT에 없음');
      var where;
      if (offers.length) {
        var sel = selectedNames();
        var other = ottNames(offers).filter(function (n) { return sel.indexOf(n) < 0; });
        where = other.length ? (other.join(' · ') + '에 있어요') : ottNames(offers).join(' · ') + '에 있어요';
      } else if (w.availability_checked === false) {
        where = '시청 정보를 아직 못 찾았어요';
      } else {
        where = '국내 OTT에는 없어요';
      }
      return { cls: 'off', label: '볼 수 없어요', where: where, badge: '', veil: veil };
    }

    function whereLine(w, i) {
      var year = w.year ? (w.year + ' · ') : '';
      return year + i.where;
    }

    function cardHTML(w, opt) {
      opt = opt || {};
      var p = primaryApp(w);
      var i = info(w);
      var thumb = w.poster;
      var showRank = opt.showRank !== false;
      var cls = 'card card--' + i.cls + (thumb ? '' : ' card--type') + (showRank ? ' card--ranked' : '');
      var catLabel = p.category_label;
      var tag = catLabel.replace(/ (시리즈|프로그램)$/, '').slice(0, 4);
      var img = thumb
        ? '<img class="card__img" src="' + esc(thumb) + '" alt="「' + esc(w.title) + '」 포스터" width="500" height="750" loading="lazy" decoding="async">'
        : '';
      var kicker = w.yt_free ? 'YouTube 무료 공개' : (w.availability_checked === false ? '시청 정보 없음' : '포스터 준비 중');
      var alt = '<span class="card__alt" aria-hidden="true">' +
        '<span class="card__alt-kicker">' + esc(kicker) + '</span>' +
        '<span class="card__alt-title">' + esc(w.title) + '</span>' +
        '<span class="card__alt-meta">' + esc(tag) + ' ' + p.rank + '위</span></span>';
      var rankHtml = showRank ? '<span class="card__rank" aria-hidden="true">' + p.rank + '</span>' : '';
      var veilHtml = '<span class="card__veil" aria-hidden="true">' + esc(i.veil || '내 OTT에 없음') + '</span>';
      var badge = i.badge ? '<span class="card__badge">' + (i.cls === 'on' ? '<i class="dot" aria-hidden="true"></i>' : '') + '<span>' + esc(i.badge) + '</span></span>' : '';
      var aria = w.title + ' — ' + catLabel + ' ' + p.rank + '위 · ' + i.label + ' · ' + i.where + ' · 자세히 보기';
      return '<li class="' + cls + '" data-work="' + esc(w.id) + '" data-rank="' + p.rank + '" data-group="' + esc(p.group) + '" data-cat="' + esc(p.category) + '">' +
        '<button class="card__frame" type="button" data-open="' + esc(w.id) + '" aria-haspopup="dialog" aria-controls="drawer" aria-label="' + esc(aria) + '">' +
        img + alt + rankHtml + veilHtml + badge + '</button>' +
        '<div class="card__meta">' +
        '<p class="card__cat"><a href="c/' + esc(p.category) + '/index.html">' + esc(catLabel) + '</a><span>' + p.rank + '위</span></p>' +
        '<h3 class="card__title"><a href="w/' + esc(w.id) + '/index.html">' + esc(w.title) + '</a></h3>' +
        '<p class="card__where">' + esc(whereLine(w, i)) + '</p>' +
        '</div></li>';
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
    function catIdx(w) { return CAT_ORDER.indexOf(primaryApp(w).category); }

    function visibleWorks() {
      var list = scopeWorks().filter(function (w) { return inGroup(w) && inStatus(w, state.status); });
      list.sort(function (a, b) {
        var pa = primaryApp(a), pb = primaryApp(b);
        if (hasSelection()) {
          var ord = { on: 0, free: 1, off: 2 };
          var oa = ord[stateOf(a)], ob = ord[stateOf(b)];
          if (oa !== ob) return oa - ob;
        }
        if (state.scope === 'top1') return catIdx(a) - catIdx(b);
        if (pa.rank !== pb.rank) return pa.rank - pb.rank;
        return catIdx(a) - catIdx(b);
      });
      return list;
    }

    function announce(msg) {
      var el = $('#srStatus');
      if (el) el.textContent = msg;
    }
    function countsTop1() {
      var watch = 0, free = 0, miss = 0;
      top1.forEach(function (w) {
        var c = stateOf(w);
        if (c === 'on') watch++; else if (c === 'free') free++; else miss++;
      });
      return { watch: watch, free: free, miss: miss };
    }
    function describeState() {
      var n = countsTop1();
      var cnt = $('#listCount') ? $('#listCount').textContent : '';
      var tail = cnt ? ' 목록에 ' + cnt + ' 보임.' : '';
      if (state.none) return '구독 없음으로 선택했어요. YouTube 무료 ' + n.free + '편, 볼 수 없음 ' + n.miss + '편.' + tail;
      var names = selectedNames();
      if (!names.length) return 'OTT 선택을 비웠어요. 국내 OTT 전체 기준 볼 수 있음 ' + n.watch + '편, 무료 ' + n.free + '편, 볼 수 없음 ' + n.miss + '편.' + tail;
      return names.join(', ') + ' 선택. 1위 ' + top1.length + '편 가운데 볼 수 있음 ' + n.watch + '편, 무료 ' + n.free + '편, 볼 수 없음 ' + n.miss + '편.' + tail;
    }

    function updateChips() {
      $$('.chip[data-ott]').forEach(function (c) {
        var k = c.getAttribute('data-ott');
        var on;
        if (k === 'all') on = !state.none && state.otts.length === 0;
        else if (k === 'none') on = state.none;
        else on = !state.none && state.otts.indexOf(k) >= 0;
        c.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }

    function updateLive() {
      var n = countsTop1();
      var el = $('#liveCount');
      if (!el) return;
      var parts = [];
      if (state.none) parts.push('구독 없음');
      else if (state.otts.length) parts.push(esc(selectedNames().join(' · ')));
      parts.push(top1.length + '편 중 <b>' + n.watch + '</b>편 볼 수 있어요');
      if (n.free) parts.push(n.free + '편 YouTube 무료');
      if (n.miss) parts.push(n.miss + '편은 볼 수 없어요');
      var dot = hasSelection() ? '' : '<span class="dot" aria-hidden="true"></span>';
      el.innerHTML = dot + parts.join(' · ');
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

    function watchedWith(w, keys, none) {
      if (none) return freeOffers(w).length > 0 || !!w.yt_free;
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
        : '새로 볼 수 있는 작품이 없어요';
      return '<li class="mrow"><button class="mrow__btn' + (g ? '' : ' mrow__btn--zero') + '" type="button" data-add-ott="' + esc(c.key) + '" ' +
        'aria-label="' + esc(c.name) + ' 더하기 — 1위 ' + g + '편 새로 볼 수 있음, 1~5위 ' + c.gainedAll.length + '편">' +
        '<span class="mrow__name">' + esc(c.name) + '</span>' +
        '<span class="mrow__gain"><span class="mrow__delta"><b>+' + g + '</b>편 새로</span>' +
        '<span class="mrow__track"><i style="width:' + pct + '%"></i></span>' +
        '<small>1~5위 +' + c.gainedAll.length + '편</small></span>' +
        '<span class="mrow__new">' + newTxt + '</span>' +
        '<span class="mrow__cta" aria-hidden="true">더하기</span>' +
        '</button></li>';
    }
    function renderMarginal() {
      var listEl = $('#addOneList'), nowEl = $('#addOneNow'), countEl = $('#addOneCount');
      if (!listEl || !nowEl) return;
      var d = marginalData();
      var chips;
      if (state.none) chips = '<span class="marginal__nochip">구독 없음 — YouTube 무료 공개만</span>';
      else if (!d.baseKeys.length) chips = '<span class="marginal__nochip">아직 고른 OTT가 없어요 — 하나 고르면 다음에 뭘 더할지 알려 드려요</span>';
      else chips = d.baseKeys.map(function (k) {
        return '<button class="mchip" type="button" data-rm-ott="' + esc(k) + '" aria-label="' + esc(OTT_NAME[k]) + ' 빼기">' +
          esc(OTT_NAME[k]) + ' <span aria-hidden="true">×</span></button>';
      }).join('');
      nowEl.innerHTML = chips;
      if (countEl) {
        if (d.baseNone) countEl.textContent = 'YouTube 무료로 볼 수 있는 1위 ' + d.baseWatched + '편';
        else if (!d.baseKeys.length) countEl.textContent = '아직 고른 OTT가 없어요 — 아래에서 하나 골라 보세요';
        else countEl.textContent = '지금 1위 ' + d.baseWatched + '편 볼 수 있어요 · ' + (top1.length - d.baseWatched) + '편은 볼 수 없어요';
      }
      var emptyEl = $('#addOneEmpty');
      if (!d.cands.length) {
        listEl.innerHTML = '';
        if (emptyEl) {
          emptyEl.hidden = false;
          emptyEl.textContent = '7곳 모두 고르셨어요 — 이번 주 1위 ' + top1.length + '편 가운데 ' + d.baseWatched + '편을 볼 수 있어요.';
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

    var shareEl = $('#sharecard');
    var canvas = $('#shareCanvas');
    var saveBtn = $('#shareSave'), copyBtn = $('#shareCopy'), nativeBtn = $('#shareNative'), statusEl = $('#shareStatus');
    var SITE_URL = shareEl ? (shareEl.getAttribute('data-site-url') || '') : '';
    var shareBusy = false;

    function cardModel() {
      var rows = top1.map(function (w) {
        var p = primaryApp(w), i = info(w);
        return { title: w.title, cat: p.category_label.replace(/ (시리즈|프로그램)$/, ''), where: i.where, cls: i.cls, veil: i.veil };
      });
      var watch = 0, free = 0, miss = 0;
      rows.forEach(function (r) { if (r.cls === 'on') watch++; else if (r.cls === 'free') free++; else miss++; });
      var scope;
      if (state.none) scope = '구독 없음 · YouTube 무료만';
      else if (!state.otts.length) scope = '국내 OTT 전체 기준';
      else scope = '내 OTT: ' + selectedNames().join(' · ');
      return { scope: scope, watch: watch, free: free, miss: miss, total: top1.length, rows: rows, week: ds.meta.week_label, site: SITE_URL, names: selectedNames(), none: state.none };
    }
    function cardLineHTML(m) {
      var parts = ['<strong>' + m.watch + '편은 지금 볼 수 있어요</strong>'];
      if (m.free) parts.push(m.free + '편은 YouTube 무료');
      if (m.miss) parts.push(m.miss + '편은 볼 수 없어요');
      return '<span class="share__scope">' + esc(m.scope) + '</span> ' +
        m.total + '편 가운데 ' + parts.join(' · ') + ' — OTT를 고르면 ‘내 OTT: 넷플릭스’처럼 바로 바뀌어요.';
    }
    function cardCopyText(m) {
      var lines = [];
      lines.push('《1위인데, 못 봅니다》 ' + m.week + ' — ' + m.scope);
      lines.push(m.total + '편 가운데 ' + m.watch + '편은 지금 볼 수 있어요' + (m.free ? ' · ' + m.free + '편은 YouTube 무료' : '') + (m.miss ? ' · ' + m.miss + '편은 볼 수 없어요' : ''));
      var groups = [['볼 수 있어요', 'on'], ['YouTube 무료', 'free'], ['볼 수 없어요', 'off']];
      groups.forEach(function (g) {
        var rs = m.rows.filter(function (r) { return r.cls === g[1]; });
        if (!rs.length) return;
        lines.push('');
        lines.push('[' + g[0] + ' ' + rs.length + '편]');
        rs.forEach(function (r) { lines.push('- ' + r.title + ' · ' + r.cat + ' · ' + (r.cls === 'off' ? (r.veil || '내 OTT에 없음') : r.where)); });
      });
      lines.push('');
      lines.push('출처: GenRank.com · OTT 정보: TMDB/JustWatch');
      if (m.site) lines.push('https://' + m.site + '/');
      return lines.join('\n');
    }
    function setShareStatus(msg) { if (statusEl) statusEl.textContent = msg; }
    function renderShare() {
      var m = cardModel();
      var line = $('#shareLine');
      if (line) line.innerHTML = cardLineHTML(m);
      if (canvas) drawShareCard(canvas, m);
    }
    function downloadCard() {
      if (shareBusy || !canvas) return;
      shareBusy = true;
      if (saveBtn) saveBtn.setAttribute('aria-busy', 'true');
      setShareStatus('이미지를 만드는 중이에요…');
      function release() { shareBusy = false; if (saveBtn) saveBtn.removeAttribute('aria-busy'); }
      ensureCardFonts().then(function () {
        renderShare();
        function saveBlob(blob) {
          var url = URL.createObjectURL(blob);
          var a = document.createElement('a');
          var m = cardModel();
          var tag = m.none ? 'none' : (m.names.length ? m.names.join('-') : 'all');
          a.download = '1위인데-못봅니다-' + tag + '.png';
          a.href = url; document.body.appendChild(a); a.click();
          setShareStatus('공유 이미지를 저장했어요 (' + a.download + ').');
          release();
          setTimeout(function () { URL.revokeObjectURL(url); if (a.parentNode) a.parentNode.removeChild(a); }, 1500);
        }
        try {
          canvas.toBlob(function (blob) {
            if (!blob) { setShareStatus('이미지 저장에 실패했어요.'); release(); return; }
            saveBlob(blob);
          }, 'image/png');
        } catch (e) { setShareStatus('이미지 저장에 실패했어요.'); release(); }
      });
    }
    function fallbackCopy(t) {
      var ta = document.createElement('textarea');
      ta.value = t; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      return ok;
    }
    function copyCard() {
      var text = cardCopyText(cardModel());
      function done(ok) { setShareStatus(ok ? '결과 문구를 복사했어요. 붙여넣어 공유해 보세요.' : '복사가 막혔어요. 이미지로 저장해 주세요.'); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
      else done(fallbackCopy(text));
    }
    if (saveBtn) saveBtn.addEventListener('click', downloadCard);
    if (copyBtn) copyBtn.addEventListener('click', copyCard);
    if (nativeBtn && navigator.canShare && canvas) {
      var probe = new Blob(['x'], { type: 'image/png' });
      var probeFile = new File([probe], 'probe.png', { type: 'image/png' });
      if (navigator.canShare({ files: [probeFile] })) {
        nativeBtn.hidden = false;
        nativeBtn.addEventListener('click', function () {
          ensureCardFonts().then(function () {
            renderShare();
            var m = cardModel();
            canvas.toBlob(function (blob) {
              if (!blob) return;
              var f = new File([blob], '1위인데-못봅니다.png', { type: 'image/png' });
              navigator.share({ files: [f], text: cardCopyText(m) }).catch(function () {});
            }, 'image/png');
          });
        });
      }
    }

    function render() {
      updateChips();
      updateLive();
      updateTabs();
      var topEl = $('#topGrid');
      if (topEl) topEl.innerHTML = top1.map(function (w) { return cardHTML(w, { showRank: false }); }).join('');
      var list = visibleWorks();
      var grid = $('#allGrid');
      if (grid) grid.innerHTML = list.map(function (w) { return cardHTML(w, { showRank: true }); }).join('');
      var scopeLabel = state.scope === 'top1' ? '이번 주 1위' : '이번 주 1~5위';
      var sc = $('#listScope'); if (sc) sc.textContent = scopeLabel;
      var lc = $('#listCount'); if (lc) lc.textContent = list.length + '편';

      var empty = $('#empty');
      if (list.length === 0) {
        empty.hidden = false;
        var names = selectedNames();
        var title, txt;
        if (state.otts.length && state.status === 'watch') {
          title = names.join(' · ') + '에서는 이 조건의 작품을 지금 볼 수 없어요';
          txt = 'OTT를 바꾸거나 범위를 넓혀 보세요.';
        } else if (state.otts.length && state.status === 'miss') {
          title = names.join(' · ') + '에서 볼 수 없는 작품이 없어요';
          txt = '고른 OTT만으로 이 조건을 모두 볼 수 있어요.';
        } else if (state.none && state.status === 'watch') {
          title = '구독 없이 볼 수 있는 1위가 없어요';
          txt = '구독이 없으면 유료 작품은 볼 수 없어요. 무료 탭에서 YouTube 무료 공개를 확인해 보세요.';
        } else {
          title = '이 조건에 맞는 작품이 없어요';
          txt = '상태나 분야를 “전체”로 돌려 보세요.';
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
          fbTitle.textContent = fb.items.length ? ('대신 2~5위 가운데 지금 볼 수 있는 작품 — ' + fb.items.length + '편') : '';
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

    $('#ottChips').addEventListener('click', function (e) {
      var chip = e.target.closest('.chip[data-ott]');
      if (!chip) return;
      var k = chip.getAttribute('data-ott');
      if (k === 'all') {
        state.none = false; state.otts = [];
      } else if (k === 'none') {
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
        announce((t.firstChild && t.firstChild.textContent || '').trim() + ' 필터 — ' + $('#listCount').textContent + ' 보여요.');
      });
    });
    $$('.pill').forEach(function (p) {
      p.addEventListener('click', function () {
        state.group = p.getAttribute('data-group');
        render();
        announce('분야 ' + p.textContent.trim() + ' — ' + $('#listCount').textContent + ' 보여요.');
      });
    });
    $$('.seg[data-scope]').forEach(function (s) {
      s.addEventListener('click', function () {
        state.scope = s.getAttribute('data-scope');
        render();
        announce((state.scope === 'all' ? '1~5위까지' : '1위만') + ' — ' + $('#listCount').textContent + ' 보여요.');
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
    $('#addOneList').addEventListener('click', function (e) {
      var add = e.target.closest('[data-add-ott]');
      if (!add) return;
      var k = add.getAttribute('data-add-ott');
      if (state.none) state.none = false;
      if (state.otts.indexOf(k) < 0) state.otts.push(k);
      saveState(); render();
      announceMarginal(OTT_NAME[k] + ' 더하기 — ' + describeState());
    });
    $('#addOneNow').addEventListener('click', function (e) {
      var rm = e.target.closest('[data-rm-ott]');
      if (!rm) return;
      var k = rm.getAttribute('data-rm-ott');
      var i = state.otts.indexOf(k);
      if (i >= 0) state.otts.splice(i, 1);
      saveState(); render();
      announceMarginal(OTT_NAME[k] + ' 빼기 — ' + describeState());
    });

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
        var alpha = 0.12 + 0.62 * (c / (max || 1));
        var clr = alpha >= 0.5 ? 'var(--color-on-accent)' : 'var(--color-text-primary)';
        return '<td class="hot" style="background:rgba(245,245,244,' + alpha.toFixed(2) + ');color:' + clr + '">' + c + '</td>';
      }).join('');
      var mentioned = row.counts.filter(function (c) { return c > 0; }).length;
      var zeros = order.filter(function (k, i) { return row.counts[i] === 0; }).map(function (k) { return services[k] ? services[k].service : k; });
      return '' +
        '<div class="dw__sec">' +
        '<h3 class="dw__h">AI 6곳의 선택 — ' + esc(cat.label) + ' · ' + esc(mm.unit) + '</h3>' +
        '<div class="tablewrap" style="min-width:0"><table class="dw__votes"><thead><tr><th scope="col">작품</th>' + head + '</tr></thead>' +
        '<tbody><tr><th scope="row">' + esc(w.title) + '</th>' + tds + '</tr></tbody></table></div>' +
        '<p class="dw__vote-line">6곳 중 <b>' + mentioned + '곳</b>이 답변에서 이 작품을 언급했어요' +
        (zeros.length ? ' · 0번 부른 곳: ' + esc(zeros.join(', ')) : '') + '. (' + esc(mm.window) + ', ' + esc(mm.unit) + ')</p>' +
        '<p class="note">' + esc(cat.label) + ' 상위 10편을 6곳이 어떻게 골랐는지는 <a href="c/' + esc(cat.key) + '/index.html#taste">카테고리 페이지</a>에서 볼 수 있어요.</p>' +
        '</div>';
    }

    function drawerHTML(w) {
      var p = primaryApp(w);
      var cat = catByKey[p.category];
      var i = info(w);
      var h = '';
      if (w.backdrop) {
        h += '<div class="dw__hero"><img src="' + esc(w.backdrop) + '" alt="" onerror="this.style.display=\'none\'"></div>';
      } else {
        h += '<div class="dw__hero"></div>';
      }
      h += '<div class="dw__head">';
      if (w.poster) {
        h += '<div class="dw__poster"><img src="' + esc(w.poster) + '" alt="「' + esc(w.title) + '」 포스터" width="500" height="750"></div>';
      } else {
        var kick = w.yt_free ? 'YouTube 무료 공개' : (w.availability_checked === false ? '시청 정보 없음' : '국내 OTT에는 없어요');
        h += '<div class="dw__poster dw__poster--type"><span>' + esc(kick) + '</span></div>';
      }
      h += '<div class="dw__headtext">';
      h += '<p class="dw__kicker">' + esc(p.category_label) + ' · ' + p.rank + '위 · ' + esc(ds.meta.week_label) + '</p>';
      h += '<h2 id="drawerTitle" class="dw__title">' + esc(w.title) + '</h2>';
      var sub = [];
      if (w.year) sub.push(w.year);
      if (w.note) sub.push(w.note);
      sub.push('GenRank 점수 ' + p.score.toFixed(1));
      if (p.previous_rank) sub.push('지난주 ' + p.previous_rank + '위');
      h += '</div></div>';
      h += '<div class="dw__body">';
      h += '<p class="dw__sub">' + esc(sub.join(' · ')) + '</p>';

      var vcls = i.cls, vk, vv;
      if (i.cls === 'on') { vk = '볼 수 있어요'; vv = i.where + ' 구독으로 볼 수 있어요'; }
      else if (i.cls === 'free') {
        vk = freeOffers(w).length ? '무료로 볼 수 있어요' : 'YouTube 무료 공개';
        vv = freeOffers(w).length ? (i.where + '에서 무료로 공개 중이에요' + (ottOffers(w).length === 0 ? ' (OTT 아님)' : '')) : '공식 YouTube 채널에서 전편을 무료로 볼 수 있어요';
      } else {
        vk = '볼 수 없어요';
        var oo = ottOffers(w);
        if (oo.length) {
          var other = ottNames(oo).filter(function (n) { return selectedNames().indexOf(n) < 0; });
          vv = state.none
            ? ('구독 없이는 볼 수 없고, ' + ottNames(oo).join(' · ') + '에 있어요')
            : (other.length ? ('내 OTT에는 없고, ' + other.join(' · ') + '에 있어요') : (ottNames(oo).join(' · ') + '에 있어요'));
        } else {
          vv = w.availability_checked === false ? 'TMDB에서 이 작품을 찾지 못해 아직 확인하지 못했어요' : '국내 OTT에서는 볼 수 있는 곳이 없어요';
        }
      }
      h += '<div class="dw__verdict dw__verdict--' + vcls + '" data-verdict><span class="dw__verdict-k">' + esc(vk) + '</span><span class="dw__verdict-v">' + esc(vv) + '</span></div>';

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
        h += '<p class="dw__none"><b>' + esc(w.yt_free ? 'YouTube 무료 공개' : (w.availability_checked === false ? '시청 정보를 아직 못 찾았어요' : '국내 OTT에서는 볼 수 없어요')) + '</b> · 확인일 ' + esc(w.availability_verified_at || '') + '. ' +
          (w.yt_free ? '공식 YouTube 채널에서 전편을 무료로 볼 수 있는 예능이에요. ' : '') +
          'GenRank.com에서 이 작품이 어떤 질문에 어떻게 답해졌는지 볼 수 있어요.</p>';
      }
      h += '</div>';

      h += privateVoteLine(cat, w);

      h += '<div class="dw__sec"><h3 class="dw__h">출처 · ' + esc(ds.meta.week_label) + ' (' + esc(ds.meta.edition_date) + ' 판)</h3>' +
        '<div class="dw__src">' +
        '<a href="' + esc(w.genrank_url) + '" target="_blank" rel="noopener">GenRank.com에서 「' + esc(w.title) + '」 보기<small>이 작품이 언급된 질문·답변·순위 기록</small></a>' +
        '<a href="' + esc(p.genrank_url) + '" target="_blank" rel="noopener">GenRank.com 「' + esc(p.category_label) + '」 순위 전체 보기<small>질문 ' + esc(cat && cat.question_count || '') + '개 합쳐서 · 이번 주 전체 순위</small></a>' +
        '<a href="' + esc(w.genrank_url) + '" target="_blank" rel="noopener">포스터·배경 이미지: TMDB<small>This product uses the TMDB API but is not endorsed or certified by TMDB.</small></a>' +
        (cat && cat.questions ? '<a href="q/' + esc(cat.key) + '/index.html">이 분야 질문 ' + cat.questions.length + '개 — 질문마다 1위가 달라진 기록</a>' : '') +
        '</div></div>';

      h += '<div class="dw__more">' +
        '<a class="btn btn--primary" href="w/' + esc(w.id) + '/index.html">이 작품 자세히 보기</a>' +
        '<a class="btn" href="ott/' + esc(state.otts[0] || 'netflix') + '/index.html">OTT별로 보기</a>' +
        '</div>';

      h += '<div class="dw__foot"><span>출처: <b>GenRank.com</b> · ' + esc(ds.meta.week_label) + '</span><span>AI가 추천한 순위는 품질·판매 순위가 아니에요</span></div>';
      h += '</div>';
      return h;
    }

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
    initCopyUrl();
    initHome();
    initHeat();
    initQBoard();
  });
})();
