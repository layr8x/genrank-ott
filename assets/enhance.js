/* 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》 — enhance.js (전 페이지 공통, 바닐라)
   - 포스터 이미지 실패 시 타이포그래피 프레임 폴백
   - 홈이 아닌 페이지: 포스터 클릭 → 작품 상세 페이지로 이동
   - 링크 복사 버튼(작품 페이지)
   - AI 6곳 표심 히트맵 (클릭 강조 · 정렬)
   - 질문별 1위 보드 (탭 전환 · 키보드 화살표)
   홈의 OTT 선택·목록·계산기·공유 카드는 React 19 + Astryx 아일랜드(assets/bundle/genrank.js)가 맡는다. */
(function () {
  'use strict';

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };

  /* ── 포스터 이미지 폴백 ── */
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (t && t.tagName === 'IMG' && t.classList && t.classList.contains('row__img')) {
      var row = t.closest('.row');
      if (row) row.classList.add('row--imgfail');
    }
  }, true);

  /* ── 링크 복사 ── */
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

  /* ── 서브페이지 포스터 클릭 → 작품 페이지 ── */
  function initCardLinks() {
    if (document.body.classList.contains('page--home')) return;
    document.addEventListener('click', function (e) {
      var opener = e.target.closest ? e.target.closest('[data-open]') : null;
      if (!opener) return;
      e.preventDefault();
      var id = opener.getAttribute('data-open');
      if (id) window.location.href = opener.getAttribute('data-href') || ('w/' + encodeURIComponent(id) + '/index.html');
    });
  }

  /* ── 6곳 표심 히트맵 ── */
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

  /* ── 질문별 1위 보드 ── */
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

  /* v9 — 사각지대 진단 탭 (React 가 마운트되지 않을 때의 SSR 폴백) + 상황 스위치 폴백 */
  function initInsights() {
    var tabs = $$('[data-ins-tab]');
    var panels = $$('[data-ins-panel]');
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        var k = t.getAttribute('data-ins-tab');
        if (document.querySelector('#insightsApp [data-ins-tab].ins-tab') === null) return;
        tabs.forEach(function (x) {
          var on = x === t;
          x.classList.toggle('is-on', on);
          x.setAttribute('aria-selected', on ? 'true' : 'false');
          x.setAttribute('tabindex', on ? '0' : '-1');
        });
        panels.forEach(function (p) { p.hidden = p.getAttribute('data-ins-panel') !== k; });
      });
    });
    var mtext = document.getElementById('heroMoment');
    var moments = $$('.moment[data-moment]');
    var M = {
      cancel: '구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에 확인하세요.',
      pay: 'OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요.',
      friday: '금요일 밤 9시 — AI 6곳 1위 9편 가운데 내 OTT에서 지금 볼 수 있는 것만 골라 드려요.'
    };
    moments.forEach(function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-moment');
        moments.forEach(function (x) {
          var on = x === b;
          x.classList.toggle('is-on', on);
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        if (mtext && M[k]) mtext.textContent = M[k];
      });
    });
  }

  /* v13 — 부록(접이식) 토글 · 4탭 전환 · 해시(#list·#allworks·#insights·#taste·#data·#wow·#quiz…)로 들어오면 해당 탭을 펼친다 */
  function initAppendix() {
    var sec = document.getElementById('appendix');
    if (!sec) return;
    var body = document.getElementById('appxBody');
    var btn = document.getElementById('appxToggle');
    var tabs = $$('[data-appx-tab]', sec);
    var panels = $$('[data-appx-panel]', sec);
    if (!body || !btn) return;
    function setOpen(on) {
      body.hidden = !on;
      btn.setAttribute('aria-expanded', on ? 'true' : 'false');
      sec.classList.toggle('is-open', on);
      var k = btn.querySelector('.appx__togglek');
      if (k) k.textContent = on ? '부록 접기' : '부록 펼치기';
    }
    function setTab(k) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-appx-tab') === k;
        t.classList.toggle('is-on', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.setAttribute('tabindex', on ? '0' : '-1');
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute('data-appx-panel') !== k;
      });
    }
    btn.addEventListener('click', function () {
      setOpen(body.hidden);
    });
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        setTab(t.getAttribute('data-appx-tab'));
      });
    });
    var HASH = {
      list: 'proof', allworks: 'proof', addone: 'proof', insights: 'bias', taste: 'bias',
      wow: 'weekly', quiz: 'weekly', weekSummary: 'weekly', data: 'source', appendix: 'proof'
    };
    function fromHash() {
      var h = (window.location.hash || '').replace('#', '');
      if (!h || h === 'receipt' || h === 'top') return;
      var k = HASH[h];
      if (!k) return;
      setOpen(true);
      setTab(k);
      var el = document.getElementById(h);
      if (el) setTimeout(function () { el.scrollIntoView({block: 'start'}); }, 40);
    }
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }

  /* v13.2 — 영수증 「이번 주 내 OTT 변동」 띠 → 부록 주간 탭 #wow 로 이동 + 대표 이동 작품 행 강조
     v13.3 — 대표 이동 작품이 WoW TOP3 밖(예: 지구마불 세계여행 +2)이면 「전체 변동 목록」을 펼쳐
     그 행으로 스크롤하고 is-jump(지속 강조) + is-flash(깜빡임) 를 준다. 강조는 다시 누르면 새 행으로 옮겨간다. */
  function initReceiptWow() {
    document.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('[data-rcpt-wow]') : null;
      if (!btn) return;
      if (window.location.hash !== '#wow') window.location.hash = '#wow';
      else window.dispatchEvent(new HashChangeEvent('hashchange'));
      var work = btn.getAttribute('data-work');
      if (!work) return;
      setTimeout(function () {
        var wow = document.getElementById('wow');
        if (!wow) return;
        var rows = wow.querySelectorAll('[data-work]');
        var row = null;
        for (var i = 0; i < rows.length; i++) {
          if (rows[i].getAttribute('data-work') === work) { row = rows[i]; break; }
        }
        if (!row) return;
        /* 접힌 전체 변동 목록 안의 행이면 먼저 펼친다 */
        var det = row.closest ? row.closest('details') : null;
        if (det && !det.open) det.open = true;
        var prev = wow.querySelectorAll('.is-jump');
        for (var j = 0; j < prev.length; j++) prev[j].classList.remove('is-jump');
        var fl = wow.querySelectorAll('.is-flash');
        for (var k = 0; k < fl.length; k++) fl[k].classList.remove('is-flash');
        row.classList.add('is-jump');
        void row.offsetWidth;
        row.classList.add('is-flash');
        row.scrollIntoView({block: 'center'});
      }, 420);
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initCopyUrl();
    initCardLinks();
    initHeat();
    initQBoard();
    initInsights();
    initAppendix();
    initReceiptWow();
  });
})();
