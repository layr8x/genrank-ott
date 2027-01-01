import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {ToggleButton, ToggleButtonGroup} from '@astryxdesign/core/ToggleButton';

import {OTT_KEY_STORE, makeIndex} from './logic.js';
import {OttMark} from './Logos.jsx';
import {
  computeReceipt, computeCancelSim, compareSnapshot, snapshotOf, deepLinks,
  won, SWAP_APPLY_LABEL, GENRANK_SOURCE_URL, REFRESH_LABEL, RECEIPT_KICKER, nextRefreshLabel, REFRESH_WORKFLOW_URL,
  cancelTargets, receiptText, defaultCheckDate, normalizeCheckDate, icsContent, icsFilename,
  CANCEL_CHECKLIST, CANCEL_LINKS, CHECK_KEY_STORE, CANCEL_STATE_KEY,
  migrateCancelState, ottCancelState, cancelDone, setCancelCheck, setCancelDate,
  ddayInfo, cancelSummary,
} from './receipt.js';
import PRICING from './ott_pricing.json';
import {IconCheck, IconStamp} from './icons.jsx';
import {useStore, effective, initState, select, toggleSim, resetSim, applySim, setVerdict, requestPlayTab} from './store.js';
import {VERDICTS, parseShare, shareUrl, verdictLine, modeInfo} from './court.js';

/* v13.2 — 직전 저장 판정 스냅샷(localStorage gr-ott:last_receipt). 월 요금·연 낭비액·커버 수·요약만 남긴다. */
export const SNAP_KEY_STORE = 'gr-ott:last_receipt';

function loadLastSnapshot() {
  try {
    const raw = localStorage.getItem(SNAP_KEY_STORE);
    if (raw == null) return null;
    const s = JSON.parse(raw);
    if (s && typeof s === 'object' && typeof s.monthly === 'number' && typeof s.waste_yearly === 'number' && typeof s.covered === 'number' && typeof s.core === 'string') return s;
  } catch (e) {
    /* ignore */
  }
  return null;
}

function saveSnapshot(snap) {
  try {
    localStorage.setItem(SNAP_KEY_STORE, JSON.stringify(snap));
  } catch (e) {
    /* ignore */
  }
}

/* ── v13.2 「이번 주 내 OTT 변동」 줄 — 누르면 부록 주간 탭 #wow 로 이동(enhance.js 위임 클릭) ── */
function WoWRow({w, dday, ddaySaved}) {
  const n = (w && w.count) || 0;
  const lead = w && w.lead;
  const dd = dday ? (
    <span className="rcpt__ddw">
      <span className="rcpt__ddsep" aria-hidden="true">{' ·'}</span>{' '}
      <b
        className="rcpt__dday tabular"
        data-rcpt-dday
        data-days={dday.days}
        data-saved={ddaySaved ? 1 : 0}
        title={ddaySaved ? `내 점검일 ${dday.long}` : `다음 점검일 ${dday.long} — 해지 실행 도구에서 점검일을 정하면 그 날짜로 바뀝니다`}
        aria-label={`점검 ${dday.label} · ${dday.long}`}
      >
        점검 {dday.label}
      </b>
    </span>
  ) : null;
  if (n > 0 && lead) {
    const up = w.dir === 'up';
    const signed = lead.delta > 0 ? `+${lead.delta}` : String(lead.delta);
    return (
      <button
        type="button"
        className="rcpt__wow"
        data-rcpt-wow
        data-count={n}
        data-jump="weekly"
        data-work={lead.id}
        data-dir={w.dir}
        data-delta={lead.delta}
        aria-label={`이번 주 내 OTT 변동 ${w.label} — ${w.move}. 부록 주간 변동 근거 보기`}
      >
        <span className="rcpt__wowk">이번 주 내 OTT 변동:</span>{' '}
        <b className="rcpt__wowc tabular">{n}편 순위 이동</b>{' '}
        <span className="rcpt__sep" aria-hidden="true">·</span>{' '}
        <span className="rcpt__wowm">
          <b className={'rcpt__wowv rcpt__wowv--' + (up ? 'up' : 'down')} aria-hidden="true">{up ? '▲' : '▼'}</b> {lead.title}{' '}
          <b className="rcpt__wowd tabular">{signed}</b>
        </span>{' '}
        <span className="rcpt__wowmeta"><span className="rcpt__wowref" data-rcpt-refresh>↻ {REFRESH_LABEL}</span>{dd}</span>
        <span className="rcpt__wowgo" aria-hidden="true">›</span>
      </button>
    );
  }
  return (
    <button type="button" className="rcpt__wow" data-rcpt-wow data-count="0" data-jump="weekly" aria-label="이번 주 내 OTT 변동 0편 — 부록 주간 변동 근거 보기">
      <span className="rcpt__wowk">이번 주 내 OTT 변동</span>{' '}
      <b className="rcpt__wowc tabular">0편</b>{' '}
      <span className="rcpt__sep" aria-hidden="true">·</span>{' '}
      <span className="rcpt__wowmeta"><span className="rcpt__wowref" data-rcpt-refresh>{REFRESH_LABEL}</span>{dd}</span>
      <span className="rcpt__wowgo" aria-hidden="true">›</span>
    </button>
  );
}

/* ── v13.2 「저장 상태 & 지난주 대비 변동」 띠 (scripts/receipt.py status_html 과 같은 DOM·문장) ── */
function StatusBand({demo, cmp, wow, dday, ddaySaved}) {
  const c = cmp || {kind: 'first', detail: '조합을 바꾸면 지난 판정과 비교해 드려요'};
  return (
    <div className="rcpt__status" data-rcpt-status data-save={demo ? 'demo' : c.kind}>
      {demo ? (
        <p
          className="rcpt__saved rcpt__saved--demo"
          data-rcpt-demo
          title="예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다"
        >
          <b>예시 조합</b> 티빙+디즈니+ · 내 OTT를 고르면 자동 저장
        </p>
      ) : (
        <p className="rcpt__saved" data-rcpt-saved data-cmp={c.kind}>
          <b className="rcpt__savedk"><IconCheck size={13} /> 이 브라우저에 저장됨</b> <span data-saved-cmp>{c.detail}</span>
        </p>
      )}
      <WoWRow w={wow} dday={dday} ddaySaved={ddaySaved} />
      <p className="rcpt__next" data-next-refresh>
        다음 자동 갱신: <b>{nextRefreshLabel()}</b> ·{' '}
        <a className="rcpt__nextlink" href={REFRESH_WORKFLOW_URL} target="_blank" rel="noopener noreferrer">
          weekly_refresh.yml
        </a>
      </p>
    </div>
  );
}

/* v13 — 첫 화면 = 「내 OTT 해지 영수증」 하나. 상황 스위치 문장(scripts/build_site.py MOMENTS 와 같은 문장) */
const MOMENTS = [
  {key: 'cancel', label: '구독 해지 전', text: '구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에 확인하세요.'},
  {key: 'pay', label: '결제 직전 30초', text: 'OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요.'},
  {key: 'friday', label: '금요일 밤', text: '금요일 밤 9시 — AI 6곳 1위 9편 가운데 내 OTT에서 지금 볼 수 있는 것만 골라 드려요.'},
];

/* v17 — 판결 저장(gr-ott:verdict_v1): {v:'guilty'|'innocent', otts, none, at}. 프라이빗 모드(localStorage 차단)면 조용히 null. */
export const VERDICT_KEY_STORE = 'gr-ott:verdict_v1';
function loadVerdictStore() {
  try {
    const raw = localStorage.getItem(VERDICT_KEY_STORE);
    if (raw == null) return null;
    const o = JSON.parse(raw);
    if (o && (o.v === 'guilty' || o.v === 'innocent')) return o.v;
  } catch (e) {
    /* ignore */
  }
  return null;
}
function saveVerdictStore(v, otts, none) {
  try {
    localStorage.setItem(VERDICT_KEY_STORE, JSON.stringify({v: v, otts: otts, none: !!none, at: new Date().toISOString()}));
  } catch (e) {
    /* ignore — 메모리 상태(store)로 계속 동작 */
  }
}

/* v7.2 — URL 쿼리(?ott=netflix,tving · ?ott=none · &v=guilty|innocent) → 상태. 쿼리가 있으면 저장값보다 우선. */
function queryState(OTT) {
  try {
    const share = parseShare(window.location.search, OTT);
    if (share.hasOtt) return {otts: share.otts, none: share.none};
  } catch (e) {
    /* ignore */
  }
  return null;
}

function ottQuery(st) {
  if (st.none) return 'none';
  if (st.otts.length) return st.otts.join(',');
  return '';
}

function syncUrl(st) {
  try {
    const url = new URL(window.location.href);
    const q = ottQuery(st);
    if (q) url.searchParams.set('ott', q);
    else url.searchParams.delete('ott');
    /* v7.2 — 사람이 읽는 ?ott=netflix,tving 그대로 (URLSearchParams 가 쉼표를 %2C 로 바꾸지 않게) */
    const search = url.searchParams.toString().replace(/%2C/gi, ',');
    const next = url.pathname + (search ? `?${search}` : '') + url.hash;
    window.history.replaceState(null, '', next);
  } catch (e) {
    /* ignore */
  }
}

/* v13 — 첫 방문(쿼리도 저장값도 없음)은 「예시 미리보기」(티빙 + 디즈니+)로 시작한다.
   예시는 localStorage 에 저장하지 않고, 아무 칩이나 누르거나 「이 조합으로 확정」을 누르면 그때부터 실제 선택이다. */
export function loadInitialState(OTT) {
  let shareVerdict = null;
  try {
    shareVerdict = parseShare(window.location.search, OTT).verdict;
  } catch (e) {
    /* ignore */
  }
  const verdict = shareVerdict || loadVerdictStore() || null;
  const fromQuery = queryState(OTT);
  if (fromQuery) return {otts: fromQuery.otts, none: fromQuery.none, demo: false, sim: [], verdict};
  try {
    const raw = localStorage.getItem(OTT_KEY_STORE);
    if (raw != null) {
      const saved = JSON.parse(raw);
      if (Array.isArray(saved)) {
        if (saved.indexOf('none') >= 0) return {otts: [], none: true, demo: false, sim: [], verdict};
        const valid = saved.filter((k) => OTT.indexOf(k) >= 0);
        return {otts: valid, none: false, demo: false, sim: [], verdict};
      }
    }
  } catch (e) {
    /* ignore */
  }
  return {otts: [], none: false, demo: true, sim: [], verdict};
}

function copyPlain(text, done) {
  const fallback = () => {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      done();
    } catch (e) {
      /* ignore */
    }
  };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, fallback);
  else fallback();
}

/* ── v13 해지 시뮬레이션 결과 띠 (scripts/receipt.py sim_html 과 같은 DOM·문장) ── */
function SimBand({sim, onReset, onApply}) {
  const h = sim.headline;
  return (
    <div className="rcpt__sim" data-sim data-saved={sim.saved_yearly} data-lost={sim.lost_top1} role="status" aria-live="polite">
      <p className="rcpt__simk">
        <span className="rcpt__simtag">해지 시뮬</span>
        <span data-sim-what>{sim.what}</span>
      </p>
      <p className="rcpt__hl rcpt__simhl">
        <span className="rcpt__hlead">{h.lead}</span>
        <b className="rcpt__hval tabular" data-sim-saved>{h.value}</b>
        <span className="rcpt__htail">{h.tail}</span>
      </p>
      <dl className="rcpt__simdl">
        <div className="rcpt__simrow">
          <dt>잃는 AI 1위</dt>
          <dd>
            <b data-sim-lost>{sim.lost_top1}편</b> <span data-sim-titles>{sim.lost_line}</span>
          </dd>
        </div>
        <div className="rcpt__simrow">
          <dt>전체 {sim.all_total}편</dt>
          <dd data-sim-all>{sim.all_line}</dd>
        </div>
        <div className="rcpt__simrow">
          <dt>해지 후 요금</dt>
          <dd data-sim-after>{sim.after_line}</dd>
        </div>
      </dl>
      <div className="rcpt__simbtns">
        <button type="button" className="rcpt__sbtn" data-sim-reset onClick={onReset}>
          원래대로
        </button>
        <button type="button" className="rcpt__sbtn rcpt__sbtn--go" data-sim-apply onClick={onApply}>
          이 조합으로 확정
        </button>
      </div>
    </div>
  );
}

/* ── v13.1 교체 처방 블록 (scripts/receipt.py swap_block 과 같은 DOM·문장) ── */
function SwapBlock({swap, onApply}) {
  return (
    <div className="rcpt__swap" data-rcpt-swap data-to={swap.to_keys.join(',')}>
      <div className="rcpt__swaptxt">
        <span className="rcpt__swaptag">교체 처방</span>
        <b className="rcpt__swaproute" data-swap-route>{swap.route}</b>
        <span className="rcpt__swapgain">
          <b data-swap-save>{swap.save_text}</b> · <b data-swap-add>{swap.add_text}</b>
          {swap.top1_text ? <> · <span data-swap-top1>{swap.top1_text}</span></> : null}
        </span>
      </div>
      <button type="button" className="rcpt__swapbtn" data-swap-apply onClick={onApply}>
        {SWAP_APPLY_LABEL}
      </button>
    </div>
  );
}

/* v18.0 G4 — 390px 파레토 카드 이름 2줄 이내: OTT 약칭(넷플·티빙·웨이브·왓챠). scripts/receipt.py pareto_short 와 같은 값 */
const OTT_SHORT = {netflix: '넷플', tving: '티빙', coupangplay: '쿠팡', wavve: '웨이브', disneyplus: '디즈니+', watcha: '왓챠', laftel: '라프텔'};
function paretoShort(s) {
  if (s.free) return s.label;
  return (s.keys || []).map((k) => OTT_SHORT[k] || k).join('·');
}

/* ── v13.1 파레토 최적 조합 미니 비교 (영수증 바로 아래 접이식) ── */
function ParetoStrip({m, onApply}) {
  const steps = m.pareto || [];
  if (m.mode === 'empty' || !steps.length) return null;
  const chain = steps.map((s) => `${s.cost_label} ${s.count_label}`).join(' → ');
  return (
    <details className="rcpt__pareto" data-rcpt-pareto>
      <summary className="rcpt__pareto-sum">
        <span className="rcpt__pareto-k">파레토 최적 조합</span>
        <span className="rcpt__pareto-v">
          <span className="rcpt__pv-full">예산별 최다 커버 {steps.length}단계</span>
          <span className="rcpt__pv-short">{steps.length}단계</span>
        </span>
        <svg className="rcpt__pareto-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d="M4 6l4 4 4-4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </summary>
      <p className="rcpt__pareto-chain">{chain}</p>
      <div className="rcpt__pareto-list" role="group" aria-label="예산별 파레토 최적 조합 — 누르면 영수증에 적용">
        {steps.map((s) => (
          <button
            key={s.free ? 'free' : s.keys.join(',')}
            type="button"
            className={'rcpt__pc' + (s.current ? ' is-cur' : '')}
            data-pareto-step={s.free ? 'free' : s.keys.join(',')}
            aria-pressed={s.current ? 'true' : 'false'}
            onClick={() => onApply(s)}
          >
            <span className="rcpt__pccost tabular">{s.cost_label}</span>
            <b className="rcpt__pcname rcpt__pcname--full">{s.label}</b>
            <b className="rcpt__pcname rcpt__pcname--short">{paretoShort(s)}</b>
            <span className="rcpt__pccount tabular">{s.count_label}</span>
            <span className="rcpt__pcmeta">{s.meta}</span>
          </button>
        ))}
      </div>
    </details>
  );
}

/* ── v14 해지 실행 도구 — 영수증 바닥 [이 판정 링크 복사] 옆 접이식 details (scripts/receipt.py tools_html 과 같은 DOM)
   · OTT별 체크리스트 + OTT별 점검일 — localStorage gr-ott:cancel_check_v2 {version:2, otts:{key:{checks, date}}}
   · v13.4 전역 키(gr-ott:cancel_check)는 첫 대상 OTT로 1회 마이그레이션
   · 대상이 2곳 이상이면 OTT별 고르기 알약 · 점검 D-day 배지 · 공식 해지 안내 링크 · 텍스트 복사 · .ics ── */
export function loadCancelStore(targets) {
  let v2 = null;
  let v1 = null;
  try {
    v2 = localStorage.getItem(CANCEL_STATE_KEY);
    v1 = localStorage.getItem(CHECK_KEY_STORE);
  } catch (e) {
    /* localStorage 비활성(프라이빗 모드 등) — 저장 없이 메모리로만 동작 */
  }
  const r = migrateCancelState(v2, v1, targets);
  if (r.migrated) {
    try {
      localStorage.setItem(CANCEL_STATE_KEY, JSON.stringify(r.state));
    } catch (e) {
      /* ignore */
    }
  }
  return r.state;
}

function persistCancelState(state) {
  try {
    localStorage.setItem(CANCEL_STATE_KEY, JSON.stringify(state));
  } catch (e) {
    /* ignore */
  }
}

const TOOL_NOTE = '해지는 각 OTT 공식 앱·웹에서 직접 진행해요. 내려받은 .ics 파일을 캘린더 앱에서 열어 추가하면 점검일 09:00(KST) 알림이 등록돼요.';

function ActionTools({m, sim, targets, open, onToggleOpen, cancelState, onCancelState}) {
  const [active, setActive] = useState(targets[0]);
  const [draft, setDraft] = useState(null);
  const [msg, setMsg] = useState('');
  const msgTimer = useRef(null);
  useEffect(() => () => clearTimeout(msgTimer.current), []);
  const say = (t) => {
    setMsg(t);
    clearTimeout(msgTimer.current);
    msgTimer.current = setTimeout(() => setMsg(''), 5000);
  };

  const targetKey = targets.join(',');
  useEffect(() => {
    if (targets.indexOf(active) < 0) {
      setActive(targets[0]);
      setDraft(null);
    }
    /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, [targetKey]);

  const key = targets.indexOf(active) >= 0 ? active : targets[0];
  const cur = ottCancelState(cancelState, key);
  const now = new Date();
  const defDate = defaultCheckDate(now);
  const savedDate = cur.date;
  const effDate = savedDate || defDate;
  const shownDate = draft !== null ? draft : effDate;
  const dd = ddayInfo(normalizeCheckDate(effDate) || defDate, now);
  const done = cancelDone(cancelState, key);
  const summary = cancelSummary(cancelState, targets, now, {default_date: defDate});
  const names = targets.map((k) => (CANCEL_LINKS[k] ? CANCEL_LINKS[k].name : k));
  const tgt = names.join('·');

  const toggle = (id) => {
    const on = cur.checks[id] !== true;
    onCancelState(setCancelCheck(cancelState, key, id, on));
  };

  const onDate = (v) => {
    setDraft(v);
    const d = normalizeCheckDate(v);
    if (d) {
      const next = setCancelDate(cancelState, key, d);
      onCancelState(next);
      persistCancelState(next);
    }
  };

  const onCopyText = () => {
    const text = receiptText(m, sim);
    say('텍스트 영수증을 복사했어요 — 단톡방·메모에 붙여넣어 보세요');
    copyPlain(text, () => {});
  };

  const onIcs = () => {
    const d = normalizeCheckDate(shownDate) || defDate;
    const next = setCancelDate(cancelState, key, d);
    onCancelState(next);
    persistCancelState(next);
    setDraft(null);
    const text = icsContent(m, sim, {date: d, now: new Date()});
    const fname = icsFilename(d);
    try {
      const blob = new Blob([text], {type: 'text/calendar;charset=utf-8'});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.rel = 'noopener';
      a.download = fname;
      a.style.display = 'none';
      document.body.appendChild(a);
      a.click();
      /* 임시 앵커는 바로 회수(DOM 에 [download] 를 남기지 않는다) · Blob URL 은 잠시 뒤 해제 */
      try {
        document.body.removeChild(a);
      } catch (e) {
        /* ignore */
      }
      setTimeout(() => {
        try {
          URL.revokeObjectURL(url);
        } catch (e) {
          /* ignore */
        }
      }, 1500);
      say(`내려받기 시작 — ${fname} (해지 점검일 ${d} 09:00 KST)`);
    } catch (e) {
      say('내려받기를 시작하지 못했어요 — 브라우저 다운로드 설정을 확인해 주세요.');
    }
  };

  return (
    <details className="rcpt__tools" data-rcpt-tools open={open}>
      <summary
        className="rcpt__toolbtn"
        data-rctool-toggle
        aria-controls="rcptTools"
        onClick={(e) => {
          e.preventDefault();
          onToggleOpen();
        }}
      >
        <span className="rcpt__toolk">해지 실행 도구</span>
        <span className="rcpt__toolv" data-rctool-summary>{summary.text}</span>
        <svg className="rcpt__toolchev" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false">
          <path d="M4 6l4 4 4-4" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </summary>
      <div className="rctool" id="rcptTools" data-rctool data-rctool-targets={targets.join(',')} role="group" aria-label="해지 실행 도구">
        <div className="rctool__head">
          <p className="rctool__k">
            해지 전 확인
            <span className="rctool__prog" data-rctool-prog aria-live="polite">확인 {done}/{CANCEL_CHECKLIST.length}</span>
          </p>
          <p className="rctool__t">
            대상 <b data-rctool-target>{tgt}</b>
          </p>
        </div>
        {targets.length > 1 ? (
          <div className="rctool__otts" role="group" aria-label="OTT별 체크리스트 고르기 — OTT마다 체크와 점검일을 따로 저장해요">
            {targets.map((k) => (
              <button
                key={k}
                type="button"
                className={'rctool__ott' + (k === key ? ' is-on' : '')}
                data-rctool-ott={k}
                aria-pressed={k === key ? 'true' : 'false'}
                onClick={() => {
                  setActive(k);
                  setDraft(null);
                  say('');
                }}
              >
                {CANCEL_LINKS[k] ? CANCEL_LINKS[k].name : k}
              </button>
            ))}
          </div>
        ) : null}
        {dd ? (
          <p className="rctool__ddline" data-rctool-ddline>
            <span className="rctool__ddk" data-rctool-ddk>{savedDate ? '내 점검일' : '다음 점검일'}</span>{' '}
            <b className="rctool__dd tabular" data-rctool-dday data-days={dd.days} data-saved={savedDate ? 1 : 0}>{dd.text}</b>{' '}
            <span className="rctool__ddlong" data-rctool-ddaylong>· ({dd.weekday}) 09:00 KST</span>
          </p>
        ) : null}
        <ol className="rctool__list" aria-label="해지 전 확인 체크리스트">
          {CANCEL_CHECKLIST.map((c) => (
            <li key={c.id} className="rctool__item">
              <label className="rctool__lab">
                <input type="checkbox" className="rctool__cb" data-rctool-check={c.id} checked={cur.checks[c.id] === true} onChange={() => toggle(c.id)} />
                <span className="rctool__tx">
                  <b className="rctool__tt">{c.text}</b>
                  <small className="rctool__ts">{c.sub}</small>
                </span>
              </label>
            </li>
          ))}
        </ol>
        <p className="rctool__link">
          <span className="rctool__linkk">공식 안내</span>
          {targets.map((k, i) => {
            const l = CANCEL_LINKS[k];
            if (!l) return null;
            return (
              <React.Fragment key={k}>
                {i > 0 ? <span className="rctool__linksp" aria-hidden="true"> · </span> : null}
                <a className="rctool__a" href={l.url} target="_blank" rel="noopener noreferrer" data-rctool-link={k}>
                  {l.label} <span aria-hidden="true">↗</span>
                </a>
              </React.Fragment>
            );
          })}
        </p>
        <div className="rctool__acts">
          <button type="button" className="rctool__btn rctool__btn--ink" data-rctool-copytext onClick={onCopyText}>
            이 판정 텍스트로 복사
          </button>
          <div className="rctool__ics">
            <label className="rctool__dl" htmlFor="rctoolDate">점검일</label>
            <input type="date" className="rctool__date" id="rctoolDate" data-rctool-date value={shownDate} aria-label="해지 점검일" onChange={(e) => onDate(e.target.value)} />
            <button type="button" className="rctool__btn" data-rctool-ics onClick={onIcs}>
              캘린더 알림 .ics
            </button>
          </div>
        </div>
        <p className="rctool__msg" data-rctool-msg role="status" aria-live="polite">{msg}</p>
        <p className="rctool__note">{TOOL_NOTE}</p>
      </div>
    </details>
  );
}

/* ── v14 중복 구독(겹침) 경고 1줄 — 2곳 이상 고르면 (scripts/receipt.py overlap_html 과 같은 DOM·문장) ── */
function OverlapLine({ov}) {
  return (
    <p
      className="rcpt__overlap"
      data-rcpt-overlap
      data-dup={ov.dup}
      data-net={ov.net}
      data-top1dup={ov.top1_dup}
      title={ov.title}
    >
      {ov.dup > 0 ? (
        <span className="rcpt__ovtag" data-rcpt-overlap-tag>중복 구독</span>
      ) : (
        <span className="rcpt__ovtag rcpt__ovtag--ok">2곳 합계</span>
      )}{' '}
      <span className="rcpt__ovtxt">
        {ov.dup > 0 ? `겹침 ${ov.dup}편(AI 1위 ${ov.top1_dup}편) — 실질 순증 ${ov.net}편` : `겹침 0편 — 실질 순증 ${ov.net}편`}
      </span>
    </p>
  );
}

/* ── v14 「교체 비교」 접이식 1탭 비교 — 현재 vs 최적 교체 (scripts/receipt.py compare_html 과 같은 DOM) ── */
function CompareStrip({swap}) {
  if (!swap || !swap.compare) return null;
  return (
    <details className="rcpt__pareto rcpt__pareto--cmp" data-rcpt-cmp data-to={swap.to_keys.join(',')}>
      <summary className="rcpt__pareto-sum">
        <span className="rcpt__pareto-k">교체 비교</span>
        <span className="rcpt__pareto-v">
          <span className="rcpt__pv-full">현재 vs {swap.to_joined}</span>
          <span className="rcpt__pv-short">vs {swap.to_joined}</span>
        </span>
        <svg className="rcpt__pareto-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d="M4 6l4 4 4-4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </summary>
      <div className="rcpt__cmp" data-cmp-table>
        <p className="rcpt__cmphead">
          <span className="rcpt__cmpcol rcpt__cmpcol--from">현재 <b>{swap.from_joined}</b></span>
          <span className="rcpt__cmpcol rcpt__cmpcol--to">교체 <b>{swap.to_joined}</b></span>
        </p>
        {swap.compare.rows.map((r) => (
          <div key={r.key} className="rcpt__cmprow" data-cmp-row={r.key} data-dir={r.dir}>
            <span className="rcpt__cmpl">{r.label}</span>
            <b className="rcpt__cmpv rcpt__cmpv--from tabular">{r.from}</b>
            <span className="rcpt__cmparr" aria-hidden="true">→</span>
            <b className="rcpt__cmpv rcpt__cmpv--to tabular">{r.to}</b>
            <em className={'rcpt__cmpd rcpt__cmpd--' + r.dir}>{r.delta}</em>
          </div>
        ))}
      </div>
    </details>
  );
}

/* ── v16 GenRank.com 원문 딥링크 3종 — 작품 · 분야 · 질문 (scripts/receipt.py deeplinks_html 과 같은 DOM) ── */
function DeepLinks({deep}) {
  return (
    <>
      <span className="rcpt__sep" aria-hidden="true"> · </span>
      <span className="rcpt__srci">
        <span className="rcpt__srck">원문{' '}</span>
        <a className="rcpt__deep" href={deep.work.url} target="_blank" rel="noopener noreferrer" data-genrank-link="work">
          「{deep.work.title}」 <span aria-hidden="true">↗</span>
        </a>
      </span>
      <span className="rcpt__sep" aria-hidden="true"> · </span>
      <span className="rcpt__srci">
        <a className="rcpt__deep" href={deep.category.url} target="_blank" rel="noopener noreferrer" data-genrank-link="category">
          {deep.category.label} 분야 <span aria-hidden="true">↗</span>
        </a>
      </span>
      {deep.question ? (
        <>
          <span className="rcpt__sep" aria-hidden="true"> · </span>
          <span className="rcpt__srci">
            <a className="rcpt__deep" href={deep.question.url} target="_blank" rel="noopener noreferrer" data-genrank-link="question">
              질문 «{deep.question.text}» <span aria-hidden="true">↗</span>
            </a>
          </span>
        </>
      ) : null}
    </>
  );
}

/* ── v13 시그니처 — 내 OTT 해지 영수증 (scripts/receipt.py receipt_html 과 같은 DOM·클래스) ── */
function Receipt({m, sim, pricing, copied, onCopy, onExample, demo, cmp, onSimToggle, onSimReset, onSimApply, onSwapApply, tools, dday, ddaySaved, deep}) {
  const checked = pricing.checked_at || m.checked_at || '';
  const basis = pricing.basis || m.basis || '';
  const footnote = pricing.footnote || m.footnote || '';
  const cancels = new Set(sim ? sim.cancel : []);
  const head = (
    <header className="rcpt__head">
      <p className="rcpt__kicker">
        <svg className="rcpt__ico" viewBox="0 0 16 16" width="15" height="15" aria-hidden="true" focusable="false">
          <path d="M3 1.5h10v13l-1.6-1.1-1.7 1.1-1.7-1.1L6.3 14.5 4.6 13.4 3 14.5z" fill="none" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round" />
          <path d="M5.5 5h5M5.5 7.5h5M5.5 10h3" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
        </svg>
        {RECEIPT_KICKER}
      </p>
      <p className="rcpt__meta">
        GenRank.com {m.week_label} · AI 6곳 1위 {m.top1_total}편 기준 · {checked} 요금
      </p>
    </header>
  );
  const status = <StatusBand demo={demo} cmp={cmp} wow={m.my_wow} dday={dday} ddaySaved={ddaySaved} />;
  const foot = (
    <footer className="rcpt__foot">
      <div className="rcpt__bars" aria-hidden="true" />
      <p className="rcpt__src">
        <span className="rcpt__srci"><span className="rcpt__srck">출처:{' '}</span><a className="rcpt__srclink" href={GENRANK_SOURCE_URL} target="_blank" rel="noopener noreferrer" data-genrank-link="rankings">GenRank.com {m.week_label} <span className="rcpt__srcarr" aria-hidden="true">↗</span></a></span>
        {deep ? <DeepLinks deep={deep} /> : null}
        <span className="rcpt__sep" aria-hidden="true"> · </span><span className="rcpt__srci"><span className="rcpt__srck">요금 확인{' '}</span><span className="nw">{checked}</span></span>
      </p>
      {m.mode !== 'empty' || tools ? (
        <div className={'rcpt__acts' + (tools ? ' rcpt__acts--pair' : '')}>
          {m.mode !== 'empty' ? (
            <button type="button" className={'rcpt__copy' + (copied ? ' is-copied' : '')} id="copyOttLink" data-receipt-copy onClick={onCopy}>
              {copied ? '복사했어요' : '이 판정 링크 복사'}
            </button>
          ) : null}
          {tools}
        </div>
      ) : null}
      <p className="rcpt__fine">{footnote}</p>
    </footer>
  );

  if (m.mode === 'empty') {
    return (
      <aside className="rcpt" id="receipt" data-receipt data-mode="empty" data-demo={demo ? '1' : '0'} aria-label="내 OTT 해지 영수증">
        <div className="rcpt__paper">
          {head}
          {status}
          <div className="rcpt__rule" aria-hidden="true" />
          <div className="rcpt__empty" data-rcpt-empty>
            <p className="rcpt__empty-t">아직 고른 OTT가 없어요</p>
            <p className="rcpt__empty-d">위 OTT 칩을 누르면 월 요금·AI 1위 커버율·편당 구독료·손해가 이 영수증에 바로 찍혀요.</p>
            <button type="button" className="rcpt__example" data-rcpt-example onClick={onExample}>
              예시로 보기 — 티빙 + 디즈니+
            </button>
          </div>
          <div className="rcpt__rule" aria-hidden="true" />
          {foot}
        </div>
      </aside>
    );
  }

  const hl = m.headline;
  const heroBlock = hl ? (
    <div className="rcpt__hero" data-rcpt-headline data-kind={hl.kind} data-tone={hl.tone}>
      <p className="rcpt__hl">
        <span className="rcpt__hlead">{hl.lead}</span>
        <b className="rcpt__hval tabular">{hl.value}</b>
        {hl.tail ? <span className="rcpt__htail">{hl.tail}</span> : null}
      </p>
      <p className="rcpt__hsub">{hl.sub}</p>
    </div>
  ) : null;
  const stripBlock = (
    <div className="rcpt__strip">
      <div className="rcpt__cell" data-rcpt-metric="coverage">
        <span className="rcpt__cl">AI 1위</span>
        <b className="rcpt__cv tabular">{m.coverage}/{m.top1_total}</b>
        <small className="rcpt__cs">못 봄 {m.top1_miss}</small>
      </div>
      <div className="rcpt__cell" data-rcpt-metric="per-title">
        <span className="rcpt__cl">편당 가격</span>
        {m.mode === 'none' ? (
          <>
            <b className="rcpt__cv tabular">—</b>
            <small className="rcpt__cs">구독료 ₩0</small>
          </>
        ) : m.cost_per_title == null ? (
          <>
            <b className="rcpt__cv rcpt__cv--inf tabular">∞</b>
            <small className="rcpt__cs">전액 낭비</small>
          </>
        ) : (
          <>
            <b className="rcpt__cv tabular">{won(m.cost_per_title)}</b>
            <small className="rcpt__cs">/편</small>
          </>
        )}
      </div>
      <div className="rcpt__cell" data-rcpt-metric="classic">
        <span className="rcpt__cl">1위 평균 나이</span>
        {m.classic ? (
          <>
            <b className="rcpt__cv tabular">{m.classic.avg_age.toFixed(1)}년</b>
            <small className="rcpt__cs">신작 {m.classic.recent}편</small>
          </>
        ) : (
          <>
            <b className="rcpt__cv tabular">—</b>
            <small className="rcpt__cs">1위 0편</small>
          </>
        )}
      </div>
    </div>
  );

  return (
    <aside className="rcpt" id="receipt" data-receipt data-mode={m.mode} data-demo={demo ? '1' : '0'} aria-label="내 OTT 해지 영수증">
      <div className="rcpt__paper">
        {head}
        {status}
        <div className="rcpt__rule" aria-hidden="true" />
        {sim ? <SimBand sim={sim} onReset={onSimReset} onApply={onSimApply} /> : (
          <>
            {heroBlock}
            {stripBlock}
          </>
        )}
        <div className="rcpt__rule" aria-hidden="true" />
        <ul className="rcpt__items" data-rcpt-items>
          {m.mode === 'none' ? (
            <li className="rcpt__item rcpt__item--none" data-rcpt-item="none">
              <div className="rcpt__itxt">
                <div className="rcpt__r rcpt__r--top">
                  <b className="rcpt__nm">구독 없음</b>
                  <span className="rcpt__plan">OTT 구독 0곳</span>
                </div>
                <div className="rcpt__r rcpt__r--sub">
                  <span className="rcpt__fee tabular">
                    ₩0<small>/월</small>
                  </span>
                  <span className="rcpt__cnt tabular">
                    AI 1위 <b>0</b>/{m.top1_total} · 유튜브 무료 <b>{m.top1_free}</b>
                  </span>
                </div>
              </div>
            </li>
          ) : null}
          {m.items.map((it) => {
            const isSim = cancels.has(it.key);
            const cls = 'rcpt__item' + (it.waste ? ' rcpt__item--waste' : '') + (isSim ? ' rcpt__item--sim' : '');
            return (
              <li key={it.key} className={cls} data-rcpt-item={it.key} data-waste={it.waste ? 1 : 0} data-sim={isSim ? 1 : 0}>
                <div className="rcpt__itxt">
                  <div className="rcpt__r rcpt__r--top">
                    <b className="rcpt__nm">
                      <i className={`chip__dot chip__dot--${it.key}`} aria-hidden="true" />
                      {it.name}
                    </b>
                    <span className="rcpt__plan">{it.plan}</span>
                  </div>
                  <div className="rcpt__r rcpt__r--sub">
                    <span className="rcpt__fee tabular">
                      {won(it.fee)}
                      <small>/월</small>
                    </span>
                    <span className="rcpt__cnt tabular">
                      AI 1위 <b>{it.top1}</b>/{m.top1_total} · 전체 <b>{it.all}</b>/{m.all_total}
                    </span>
                  </div>
                </div>
                <div className="rcpt__act">
                  {isSim ? (
                    <span className="rcpt__stamp rcpt__stamp--sim" data-sim-stamp aria-label="해지 시뮬레이션 중">
                      해지 시뮬
                    </span>
                  ) : it.waste ? (
                    <span className="rcpt__stamp" data-rcpt-stamp aria-label="낭비 경고 — AI 추천 0편">
                      낭비 경고
                    </span>
                  ) : null}
                  <button
                    type="button"
                    className={'rcpt__simbtn' + (isSim ? ' is-on' : '')}
                    data-sim-toggle={it.key}
                    aria-pressed={isSim}
                    aria-label={`${it.name} 해지해 보기 — 실제 구독 선택은 바뀌지 않아요`}
                    onClick={() => onSimToggle(it.key)}
                  >
                    {isSim ? '해지 해제' : '해지해 보기'}
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
        <div className="rcpt__totals">
          <span className="rcpt__totk">합계</span>
          <b className="rcpt__totm tabular" data-rcpt-monthly>
            {won(m.monthly)}<small>/월</small>
          </b>
          <span className="rcpt__totsep" aria-hidden="true">·</span>
          <span className="rcpt__toty">1년</span>
          <b className="rcpt__totm rcpt__totm--year tabular" data-rcpt-yearly>
            {won(m.yearly)}<small>/년</small>
          </b>
        </div>
        {!sim && m.mode === 'selected' && m.overlap ? <OverlapLine ov={m.overlap} /> : null}
        <p className="rcpt__rx" data-rcpt-rx aria-live="polite">
          <span className="rcpt__rxk">처방</span>
          <b>{m.prescription}</b>
        </p>
        {!sim && m.mode === 'selected' && m.swap ? <SwapBlock swap={m.swap} onApply={onSwapApply} /> : null}
        {!sim && m.mode === 'selected' && !m.swap && m.pareto_optimal ? (
          <p className="rcpt__pareto-ok" data-rcpt-pareto-ok>
            <b>{m.pareto_text}</b> <span>월 {won(m.monthly)} 이하에서 {m.covered_all}편보다 많이 보는 조합이 없어요</span>
          </p>
        ) : null}
        {!sim && m.mode === 'selected' && !m.swap && !m.pareto_optimal && m.save_first ? (
          <p className="rcpt__savefirst" data-rcpt-savefirst>
            <b>{m.save_first.label}</b> <span>{m.save_first.text}</span>
          </p>
        ) : null}
        <div className="rcpt__rule rcpt__rule--dash" aria-hidden="true" />
        {foot}
      </div>
    </aside>
  );
}

/* ── v17 제2막 — 직접 판결: [유죄]/[무죄] 1탭 → 인주 스탬프 + 사건번호 + 판결문 공유 링크 복사 ──
   scripts/court.py verdict_ssr 와 같은 DOM·같은 문장. 저장은 localStorage gr-ott:verdict_v1 (차단 시 메모리 store 로 계속). */
function VerdictBlock({ds, st, eff, rcpt, onModeCta}) {
  const verdict = st.verdict;
  const mode = verdict ? modeInfo(verdict, rcpt.monthly, rcpt.waste_yearly, rcpt.top1_on, rcpt.top1_total) : null;
  const [copied, setCopied] = useState(false);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const choose = useCallback(
    (k) => {
      const next = verdict === k ? null : k;
      setVerdict(next);
      saveVerdictStore(next || '', eff.otts, eff.none);
      if (!next) {
        try {
          localStorage.removeItem(VERDICT_KEY_STORE);
        } catch (e) {
          /* ignore */
        }
      }
    },
    [verdict, eff]
  );
  const onCopy = useCallback(() => {
    const url = shareUrl(window.location.origin, window.location.pathname, eff.otts, eff.none, verdict);
    copyPlain(url, () => {
      setCopied(true);
      clearTimeout(timer.current);
      timer.current = setTimeout(() => setCopied(false), 1500);
    });
  }, [eff, verdict]);
  return (
    <div className="act2" data-verdict-box>
      <div className="act2__head">
        <p className="act2__kicker">
          <span className="act2__no">제2막</span>직접 판결
        </p>
        <h2 className="act2__h" id="verdictTitle">
          유죄인가요, 무죄인가요?
        </h2>
        <p className="act2__sub">증거를 하나만 봐도 좋아요. 지금 마음대로 판결하면 돼요.</p>
      </div>
      <div className="verdict" data-verdict={verdict || 'none'}>
        <div className="verdict__btns" role="group" aria-label="판결 고르기">
          {['guilty', 'innocent'].map((k) => (
            <button
              key={k}
              type="button"
              className={'verdict__btn verdict__btn--' + k + (verdict === k ? ' is-on' : '')}
              data-verdict-btn={k}
              aria-pressed={verdict === k}
              onClick={() => choose(k)}
            >
              <IconStamp size={15} />
              {VERDICTS[k].btn}
            </button>
          ))}
        </div>
        <div className="verdict__out" data-verdict-out hidden={!verdict} role="status" aria-live="polite">
          <span className="verdict__stamp" data-verdict-stamp>
            {verdict ? VERDICTS[verdict].stamp : ''}
          </span>
          <div className="verdict__txt">
            <p className="verdict__line" data-verdict-line>
              {verdict ? verdictLine(ds, verdict, eff.otts, eff.none) : ''}
            </p>
            <button type="button" className="verdict__copy" data-verdict-copy onClick={onCopy}>
              {copied ? '복사했어요' : '판결문 공유 링크 복사'}
            </button>
          </div>
        </div>
      </div>
      {mode ? (
        <div className={'vmode vmode--' + verdict} data-vmode-box data-vmode-key={verdict} role="status" aria-live="polite">
          <p className="vmode__top">
            <span className="vmode__badge" data-vmode-badge>{mode.badge}</span>
            <span className="vmode__kick" data-vmode-kick>{mode.kicker}</span>
          </p>
          <p className="vmode__t" data-vmode-title>{mode.title}</p>
          <p className="vmode__l" data-vmode-line>{mode.line}</p>
          <button type="button" className="vmode__cta" data-vmode-cta onClick={onModeCta}>{mode.cta}</button>
        </div>
      ) : (
        <div className="vmode" data-vmode-box data-vmode-key="none" hidden>
          <p className="vmode__top"><span className="vmode__badge" data-vmode-badge /><span className="vmode__kick" data-vmode-kick /></p>
          <p className="vmode__t" data-vmode-title />
          <p className="vmode__l" data-vmode-line />
          <button type="button" className="vmode__cta" data-vmode-cta />
        </div>
      )}
    </div>
  );
}

export default function HeroApp({ds}) {
  const ix = useMemo(() => makeIndex(ds), [ds]);
  const store = useStore();
  const st = useMemo(() => effective(store), [store]);
  const [moment, setMoment] = useState('cancel');
  const [copied, setCopied] = useState(false);
  const copiedTimer = useRef(null);
  /* v13.4 — 「해지 실행 도구」 접이식 details 열림 상태. [해지해 보기] 로 시뮬이 켜지면 자동으로 펼친다. */
  const [toolsOpen, setToolsOpen] = useState(false);

  useEffect(() => () => clearTimeout(copiedTimer.current), []);

  /* v13.2 — 직전 저장 스냅샷(gr-ott:last_receipt). 실제 선택일 때만 비교 문구를 갱신하고 새 스냅샷을 남긴다. */
  const lastSnapRef = useRef(undefined);
  if (lastSnapRef.current === undefined) lastSnapRef.current = loadLastSnapshot();
  const [cmp, setCmp] = useState(null);

  const rcpt = useMemo(() => computeReceipt(ds, PRICING, st), [ds, st]);
  const sim = useMemo(() => computeCancelSim(ds, PRICING, st, store.sim), [ds, st, store.sim]);
  const deep = useMemo(() => deepLinks(ds, rcpt), [ds, rcpt]);

  /* 실제 선택(demo=false)일 때만 localStorage·?ott= 에 저장한다. 예시 미리보기는 저장하지 않는다. */
  useEffect(() => {
    if (store.demo) return;
    try {
      localStorage.setItem(OTT_KEY_STORE, JSON.stringify(store.none ? ['none'] : store.otts));
    } catch (e) {
      /* ignore */
    }
    syncUrl(store);
    const cur = snapshotOf(rcpt);
    setCmp(compareSnapshot(lastSnapRef.current, rcpt));
    lastSnapRef.current = cur;
    saveSnapshot(cur);
    /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, [store.demo, store.none, store.otts]);

  const weekCompact = useMemo(() => {
    const m = String(ds.meta.week_label || '').match(/(\d{4})-(\d+)주/);
    const e = String(ds.meta.edition_date || '').match(/(\d+)월\s*(\d+)일/);
    const a = m ? `${m[1]} ${m[2]}주차` : ds.meta.week_label;
    const b = e ? `${e[1]}.${e[2]}` : '';
    return b ? `${a} · ${b} · AI 6곳` : `${a} · AI 6곳`;
  }, [ds]);

  const chipValues = store.demo ? ['all'] : store.none ? ['none'] : store.otts.length ? store.otts : ['all'];

  const onChips = useCallback(
    (vals) => {
      const arr = (Array.isArray(vals) ? vals : [vals]).filter(Boolean);
      const rest = arr.filter((k) => k !== 'all' && k !== 'none').filter((k, i, a) => a.indexOf(k) === i);
      /* 예시 미리보기에서도 칩은 아무것도 눌리지 않은 상태(값 ['all'])라, 첫 클릭은 새 선택의 출발점이다. */
      const prevAll = !store.none && store.otts.length === 0;
      const prevNone = store.none;
      const wantAll = arr.indexOf('all') >= 0;
      const wantNone = arr.indexOf('none') >= 0;
      if (wantAll && !prevAll) {
        select([], false);
        return;
      }
      if (wantNone && !prevNone) {
        select([], true);
        return;
      }
      if (rest.length) {
        select(rest, false);
        return;
      }
      if (wantNone && !prevAll) {
        select([], true);
        return;
      }
      select([], false);
    },
    [store]
  );

  const dockHint = store.demo
    ? '내 OTT 고르기 — 지금은 예시(티빙 + 디즈니+)'
    : store.none
    ? '구독 없음 선택 중'
    : store.otts.length
    ? store.otts.map((k) => ix.OTT_NAME[k]).join(' + ') + ' 선택 중'
    : '내 OTT 고르기';

  const copyLink = useCallback(() => {
    const q = ottQuery(st);
    const url = window.location.origin + window.location.pathname + (q ? `?ott=${q}` : '');
    copyPlain(url, () => {
      setCopied(true);
      clearTimeout(copiedTimer.current);
      copiedTimer.current = setTimeout(() => setCopied(false), 1500);
    });
  }, [st]);

  const onExample = useCallback(() => select(['tving', 'disneyplus'], false), []);
  const onSimApply = useCallback(() => {
    if (sim) applySim(sim.kept);
  }, [sim]);
  const onSimToggle = useCallback(
    (k) => {
      const turningOn = store.sim.indexOf(k) < 0;
      toggleSim(k);
      if (turningOn) setToolsOpen(true);
    },
    [store.sim]
  );
  const targets = useMemo(() => cancelTargets(rcpt, sim), [rcpt, sim]);
  /* v14 — OTT별 체크리스트·점검일(gr-ott:cancel_check_v2). 첫 마운트에 한 번 읽어(레거시 v1 마이그레이션 포함) 이 상태를 도구·D-day 배지가 함께 쓴다. */
  const [cancelState, setCancelState] = useState({version: 2, otts: {}});
  const cancelLoaded = useRef(false);
  const targetsRef = useRef(targets);
  targetsRef.current = targets;
  useEffect(() => {
    if (cancelLoaded.current) return;
    cancelLoaded.current = true;
    setCancelState(loadCancelStore(targetsRef.current));
  }, []);
  const onCancelState = useCallback((next) => {
    setCancelState(next);
    persistCancelState(next);
  }, []);
  /* v18.0 — 판결이 화면·동선을 바꾼다: 유죄는 해지 집행(도구 자동 펼침 + 청구서 강조), 무죄는 본전 회수(본전 타이머 탭 + 편성표 체크리스트). */
  const prevVerdictRef = useRef(undefined);
  useEffect(() => {
    const v = store.verdict;
    if (prevVerdictRef.current !== v) {
      if (v === 'guilty') setToolsOpen(true);
      if (v === 'innocent') requestPlayTab('timer');
      prevVerdictRef.current = v;
    }
  }, [store.verdict]);
  const onModeCta = useCallback(() => {
    try {
      if (store.verdict === 'guilty') {
        setToolsOpen(true);
        const el = document.getElementById('receipt');
        if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'});
      } else if (store.verdict === 'innocent') {
        requestPlayTab('timer');
        const el = document.getElementById('schedule');
        if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'});
      }
    } catch (e) {
      /* ignore */
    }
  }, [store.verdict]);
  const nowTick = new Date();
  const cancelSum = cancelSummary(cancelState, targets, nowTick);
  const toolsNode =
    rcpt.mode === 'selected' && targets.length ? (
      <ActionTools
        m={rcpt}
        sim={sim}
        targets={targets}
        open={toolsOpen}
        onToggleOpen={() => setToolsOpen((o) => !o)}
        cancelState={cancelState}
        onCancelState={onCancelState}
      />
    ) : null;
  const onSwapApply = useCallback(() => {
    if (rcpt.swap) select(rcpt.swap.to_keys, false);
  }, [rcpt]);
  const onParetoApply = useCallback((step) => {
    if (step.free) select([], true);
    else select(step.keys, false);
  }, []);

  return (
    <section className="hx hx--act2" id="top" aria-labelledby="claimTitle" data-vmode={store.verdict || 'none'} data-vmode-hero>
      <div className="wrap hx__in">
        <VerdictBlock ds={ds} st={store} eff={effective(store)} rcpt={rcpt} onModeCta={onModeCta} />
        <div className="hx__mast">
          <p className="hx__eyebrow">
            <span>
              <b>{weekCompact}</b>
            </span>
            <span className="moments" role="group" aria-label="상황 골라 보기">
              {MOMENTS.map((m) => (
                <button
                  key={m.key}
                  type="button"
                  className={'moment' + (moment === m.key ? ' is-on' : '')}
                  data-moment={m.key}
                  aria-pressed={moment === m.key}
                  onClick={() => setMoment(m.key)}
                >
                  {m.label}
                </button>
              ))}
            </span>
          </p>
          <h2 className="hx__h1" id="claimTitle">
            피해자 손해배상 청구서
          </h2>
          <p className="hx__sub" id="heroMoment">
            {(MOMENTS.find((m) => m.key === moment) || MOMENTS[0]).text}
          </p>
        </div>
        <div className="hero__ott" role="group" aria-label="내 OTT 선택 — 누르면 영수증이 바로 계산돼요">
          <p className="hero__otth">
            {!store.demo && !store.otts.length && !store.none ? <span className="ott__hintdot" aria-hidden="true" /> : null}
            {dockHint}
          </p>
          <div className="chips" id="ottChips">
            <ToggleButtonGroup label="내 OTT 선택" type="multiple" value={chipValues} onChange={onChips} size="sm">
              {ix.OTT.map((k) => (
                <ToggleButton key={k} value={k} label={ix.OTT_NAME[k]} tooltip={`${ix.OTT_NAME[k]} 켜고 끄기 (여러 곳을 함께 고를 수 있어요)`}>
                  <span className="chip-in">
                    <i className={`chip__dot chip__dot--${k}`} aria-hidden="true" />
                    <OttMark k={k} size={14} className="chip__logo" />
                    <span>{ix.OTT_NAME[k]}</span>
                  </span>
                </ToggleButton>
              ))}
              <ToggleButton value="none" label="구독 없음" tooltip="OTT 구독 없이 유튜브에서 무료로 볼 수 있는 작품만">
                구독 없음
              </ToggleButton>
            </ToggleButtonGroup>
          </div>
        </div>
        <Receipt
          m={rcpt}
          sim={sim}
          pricing={PRICING}
          copied={copied}
          onCopy={copyLink}
          onExample={onExample}
          demo={store.demo}
          cmp={cmp}
          onSimToggle={onSimToggle}
          onSimReset={resetSim}
          onSimApply={onSimApply}
          onSwapApply={onSwapApply}
          tools={toolsNode}
          dday={cancelSum.dday}
          ddaySaved={cancelSum.saved_date}
          deep={deep}
        />
        <div className="hx__more">
          <ParetoStrip m={rcpt} onApply={onParetoApply} />
          {!sim && rcpt.mode === 'selected' && rcpt.swap ? <CompareStrip swap={rcpt.swap} /> : null}
        </div>

      </div>
    </section>
  );
}
