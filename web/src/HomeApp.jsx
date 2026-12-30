import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {createPortal} from 'react-dom';
import {ToggleButton, ToggleButtonGroup} from '@astryxdesign/core/ToggleButton';
import {SegmentedControl, SegmentedControlItem} from '@astryxdesign/core/SegmentedControl';
import {TextInput} from '@astryxdesign/core/TextInput';
import {Button} from '@astryxdesign/core/Button';
import {Badge} from '@astryxdesign/core/Badge';
import {Drawer} from '@astryxdesign/core/Drawer';
import {BottomSheet} from '@astryxdesign/core/BottomSheet';
import {useToast} from '@astryxdesign/core/Toast';
import {StatusDot} from '@astryxdesign/core/StatusDot';
import {ProgressBar} from '@astryxdesign/core/ProgressBar';
import {Tooltip} from '@astryxdesign/core/Tooltip';
import {HoverCard} from '@astryxdesign/core/HoverCard';
import {Popover} from '@astryxdesign/core/Popover';

import {
  OTT_KEY_STORE, makeIndex, primaryApp, ottOffers, freeOffers, ottNames,
  stateOf, hasSelection, info, whereLine, altKicker, catTag, logoUrl, objParticle,
} from './logic.js';
import {drawShareCard} from './ShareCard.js';
import {OttMark} from './Logos.jsx';

const SVG_PLAY = (
  <svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">
    <path d="M2 1l9 5-9 5z" />
  </svg>
);

function loadState(OTT) {
  try {
    const saved = JSON.parse(localStorage.getItem(OTT_KEY_STORE) || '[]');
    if (Array.isArray(saved)) {
      if (saved.indexOf('none') >= 0) return {otts: [], none: true};
      return {otts: saved.filter((k) => OTT.indexOf(k) >= 0), none: false};
    }
  } catch (e) {
    /* ignore */
  }
  return {otts: [], none: false};
}

function useIsMobile(maxWidth = 640) {
  const [m, setM] = useState(() => typeof window !== 'undefined' && window.matchMedia(`(max-width: ${maxWidth}px)`).matches);
  useEffect(() => {
    const mq = window.matchMedia(`(max-width: ${maxWidth}px)`);
    const on = () => setM(mq.matches);
    mq.addEventListener('change', on);
    return () => mq.removeEventListener('change', on);
  }, [maxWidth]);
  return m;
}

/* ── 포스터 카드 ─────────────────────────────────────────── */
function Card({w, i, showRank = false, onOpen}) {
  const p = primaryApp(w);
  const thumb = w.poster;
  const cls = `card card--${i.cls}${thumb ? '' : ' card--type'}${showRank ? ' card--ranked' : ''}`;
  const marks = (i.logos || []).filter((k) => k !== 'youtube');
  const isFree = i.cls === 'free';
  const where = whereLine(w, i);
  const aria = `${w.title} — ${p.category_label} ${p.rank}위 · ${i.label} · ${i.where} · 자세히 보기`;
  return (
    <li className={cls} data-work={w.id} data-rank={p.rank} data-group={p.group} data-cat={p.category}>
      <button
        className="card__frame"
        type="button"
        data-open={w.id}
        aria-haspopup="dialog"
        aria-controls="drawer"
        aria-label={aria}
        onClick={() => onOpen(w.id)}
      >
        {thumb ? (
          <img className="card__img" src={thumb} alt={`「${w.title}」 포스터`} width="500" height="750" loading="lazy" decoding="async" />
        ) : null}
        <span className="card__alt" aria-hidden="true">
          <span className="card__alt-kicker">{altKicker(w)}</span>
          <span className="card__alt-title">{w.title}</span>
          <span className="card__alt-meta">
            {p.category_label} {p.rank}위
          </span>
        </span>
        {i.veil ? (
          <span className="card__veil" aria-hidden="true">
            <span className="card__veilpill">{i.veil}</span>
          </span>
        ) : null}
        <span className="card__hint" aria-hidden="true">
          <span>
            {i.cls === 'off' ? '왜 못 볼까?' : '어디서 볼까?'} <i>→</i>
          </span>
        </span>
      </button>
      <div className="card__meta">
        <h3 className="card__title">
          <a href={`w/${w.id}/index.html`}>{w.title}</a>
        </h3>
        <p className="card__meta-row">
          <span className="card__tags">
            {showRank ? (
              <>
                <b className="card__rk">{p.rank}위</b>
                <i className="card__sep" aria-hidden="true">·</i>
              </>
            ) : null}
            <a href={`c/${p.category}/index.html`}>{p.category_label}</a>
            {w.year ? (
              <>
                <i className="card__sep" aria-hidden="true">·</i>
                <span className="card__yr">{w.year}</span>
              </>
            ) : null}
          </span>
          <span className="card__marks" aria-hidden="true">
            {marks.map((k) => (
              <OttMark key={k} k={k} size={13} className="mark" />
            ))}
            {isFree ? (
              <HoverCard
                placement="above"
                alignment="end"
                delay={240}
                hideDelay={70}
                label={`${w.title} 무료로 보기`}
                content={
                  <div className="hfree">
                    <p className="hfree__t">유튜브에서 무료로 볼 수 있어요</p>
                    <p className="hfree__d">구독 없이 공식 유튜브 채널에서 전편을 볼 수 있는 예능이에요.</p>
                  </div>
                }
              >
                <span className="card__free">
                  <OttMark k="youtube" size={13} className="mark card__free-yt" />
                  <span>무료</span>
                </span>
              </HoverCard>
            ) : null}
          </span>
        </p>
        {where ? <p className="card__where">{where}</p> : null}
      </div>
    </li>
  );
}

/* ── 상세 드로어 내용 ────────────────────────────────────── */
function privateVote(w, cat, ds, ix) {
  if (!cat || !cat.model_mentions) return null;
  const mm = cat.model_mentions;
  const row = mm.rows.find((r) => r.name === w.title);
  if (!row) return null;
  const services = {};
  ds.meta.panel.forEach((p) => (services[p.key] = p));
  const SHORT = {chatgpt: 'ChatGPT', naver_briefing: '네이버 브리핑', claude: 'Claude', gemini: 'Gemini', google_aio: '구글 개요', naver_tab: '네이버 AI탭'};
  const max = Math.max(...row.counts);
  const mentioned = row.counts.filter((c) => c > 0).length;
  const zeros = mm.order.filter((k, i) => row.counts[i] === 0).map((k) => (services[k] ? services[k].service : k));
  return (
    <div className="dw__sec">
      <h3 className="dw__h">
        AI 6곳은 몇 번 이야기했을까요 — {cat.label} · {mm.unit}
      </h3>
      <ul className="dw__vlist">
        {mm.order
          .map((k, i) => ({k, c: row.counts[i]}))
          .sort((a, b) => b.c - a.c || mm.order.indexOf(a.k) - mm.order.indexOf(b.k))
          .map(({k, c}) => {
            const svc = services[k];
            const w = max ? Math.round((100 * c) / max) : 0;
            return (
              <li key={k} className={'dw__vrow' + (c === 0 ? ' is-zero' : '') + (c === max && c > 0 ? ' is-top' : '')}>
                <span className="dw__vname">
                  {SHORT[k] || (svc ? svc.service : k)}
                  <em>{svc ? svc.model : ''}</em>
                </span>
                <span className="dw__vbar" aria-hidden="true">
                  <i style={{width: w + '%'}} />
                </span>
                <span className="dw__vnum">{c}</span>
              </li>
            );
          })}
      </ul>
      <p className="dw__vote-line">
        6곳 중 <b>{mentioned}곳</b>이 답변에서 이 작품을 이야기했어요{zeros.length ? ' · 한 번도 안 부른 곳: ' + zeros.join(', ') : ''}. ({mm.window}, {mm.unit})
      </p>
      <p className="note">
        {cat.label} 상위 10편을 6곳이 어떻게 골랐는지는 <a href={`c/${cat.key}/index.html#taste`}>분야 페이지</a>에서 볼 수 있어요.
      </p>
    </div>
  );
}

function DrawerContent({w, ds, ix, st, onClose, sheet = false}) {
  const p = primaryApp(w);
  const cat = ix.catByKey[p.category];
  const i = info(w, st, ds, ix);
  const selNames = st.otts.map((k) => ix.OTT_NAME[k]);
  const sub = [];
  if (w.year) sub.push(w.year);
  if (w.note) sub.push(w.note);
  sub.push('GenRank.com 점수 ' + p.score.toFixed(1));
  if (p.previous_rank) sub.push('지난주 ' + p.previous_rank + '위');

  let vk, vv, bv;
  if (i.cls === 'on') {
    bv = 'success';
    vk = '지금 볼 수 있어요';
    vv = i.short + ' 구독으로 바로 볼 수 있어요';
  } else if (i.cls === 'free') {
    bv = 'neutral';
    vk = '유튜브에서 무료';
    const fr = freeOffers(w);
    vv = fr.length ? i.where + (ottOffers(w, ix.OTT).length === 0 ? ' (OTT에는 없어요)' : '') : '공식 유튜브 채널에서 전편을 무료로 볼 수 있어요';
  } else {
    bv = 'neutral';
    vk = i.veil;
    const oo = ottOffers(w, ix.OTT);
    if (oo.length) {
      const other = ottNames(oo, ix.OTT_NAME).filter((n) => selNames.indexOf(n) < 0);
      vv = st.none
        ? '구독 없이는 볼 수 없고, ' + ottNames(oo, ix.OTT_NAME).join(' · ') + '에 있어요'
        : other.length
        ? '내 OTT에는 없고, ' + other.join(' · ') + '에 있어요'
        : ottNames(oo, ix.OTT_NAME).join(' · ') + '에 있어요';
    } else {
      vv = w.availability_checked === false ? '작품 정보를 찾지 못해 아직 어디서 볼 수 있는지 확인하지 못했어요' : '국내 OTT에서는 볼 수 있는 곳이 없어요';
    }
  }
  const offers = w.offers.slice().sort((x, y) => (st.otts.indexOf(x.ott) >= 0 ? 0 : 1) - (st.otts.indexOf(y.ott) >= 0 ? 0 : 1));

  return (
    <div className="dw" data-dw={w.id}>
      <div className="dw__top">
        <span className="dw__brandmini">작품 상세</span>
        {!sheet ? (
          <button type="button" className="drawer__close" id="drawerClose" aria-label="닫기" onClick={onClose}>
            닫기
          </button>
        ) : null}
      </div>
      {w.backdrop ? (
        <div className="dw__hero">
          <img src={w.backdrop} alt="" onError={(e) => (e.currentTarget.style.display = 'none')} />
        </div>
      ) : (
        <div className="dw__hero" />
      )}
      <div className="dw__head">
        {w.poster ? (
          <div className="dw__poster">
            <img src={w.poster} alt={`「${w.title}」 포스터`} width="500" height="750" />
          </div>
        ) : (
          <div className="dw__poster dw__poster--type">
            <span>{altKicker(w)}</span>
          </div>
        )}
        <div className="dw__headtext">
          <p className="dw__kicker">
            {p.category_label} · {p.rank}위 · {ds.meta.week_label}
          </p>
          <h2 id="drawerTitle" className="dw__title">
            {w.title}
          </h2>
        </div>
      </div>
      <div className="dw__body">
        <p className="dw__sub">{sub.join(' · ')}</p>
        <div className={`dw__verdict dw__verdict--${i.cls}`} data-verdict="">
          <Badge variant={bv} label={vk} />
          <span className="dw__verdict-v">{vv}</span>
        </div>

        <div className="dw__sec">
          <h3 className="dw__h">어디서 보기 · {w.availability_verified_at || ''} 확인</h3>
          {offers.length ? (
            offers.map((o, oi) => {
              const isFree = o.kind === 'free' || o.kind === 'ads';
              return (
                <div className="dw__offer" key={o.ott + oi}>
                  <div className="dw__offer-info">
                    <span className="dw__offer-ott">
                      <OttMark k={o.ott} size={16} className="ottmark--row" />
                      <span>{ix.OTT_NAME[o.ott] || o.ott}</span>
                    </span>
                    <span className="dw__offer-kind">
                      {o.kind_label}
                      {o.note ? ' · ' + o.note : ''}
                    </span>
                  </div>
                  <a className={'play' + (isFree ? ' play--free' : '')} href={o.url} target="_blank" rel="noopener">
                    {SVG_PLAY}
                    {(ix.OTT_NAME[o.ott] || o.ott) + '에서 보기'}
                  </a>
                </div>
              );
            })
          ) : (
            <p className="dw__none">
              <b>{w.yt_free ? '유튜브에서 무료로 볼 수 있어요' : w.availability_checked === false ? '어디서 볼지 아직 확인 중이에요' : '국내 OTT에서는 볼 수 없어요'}</b> · {w.availability_verified_at || ''} 확인.{' '}
              {w.yt_free ? '공식 유튜브 채널에서 전편을 무료로 볼 수 있는 예능이에요. ' : ''}
              GenRank.com에서 이 작품이 어떤 질문에 어떻게 답해졌는지 볼 수 있어요.
            </p>
          )}
        </div>

        {privateVote(w, cat, ds, ix)}

        <div className="dw__sec">
          <h3 className="dw__h">
            출처 · {ds.meta.week_label} ({ds.meta.edition_date} 판)
          </h3>
          <div className="dw__src">
            <a href={w.genrank_url} target="_blank" rel="noopener">
              GenRank.com에서 「{w.title}」 보기<small>이 작품이 언급된 질문·답변·순위 기록</small>
            </a>
            <a href={p.genrank_url} target="_blank" rel="noopener">
              GenRank.com 「{p.category_label}」 순위 전체 보기<small>질문 {cat && cat.question_count ? cat.question_count : ''}개 합쳐서 · 이번 주 전체 순위</small>
            </a>
            <a href={w.genrank_url} target="_blank" rel="noopener">
              포스터·배경 이미지: TMDB<small>This product uses the TMDB API but is not endorsed or certified by TMDB.</small>
            </a>
            {cat && cat.questions ? <a href={`q/${cat.key}/index.html`}>이 분야 질문 {cat.questions.length}개 — 질문마다 1위가 달라진 기록</a> : null}
          </div>
        </div>

        <div className="dw__more">
          <a className="btn btn--primary" href={`w/${w.id}/index.html`}>
            작품 상세 보기 →
          </a>
          <a className="btn" href={`ott/${st.otts[0] || 'netflix'}/index.html`}>
            OTT별로 보기
          </a>
        </div>

        <div className="dw__foot">
          <span>
            출처: <b>GenRank.com</b> · {ds.meta.week_label}
          </span>
          <span>AI가 추천한 순위는 품질·판매 순위가 아니에요</span>
        </div>
      </div>
    </div>
  );
}

/* ── 홈 앱 ───────────────────────────────────────────────── */
export default function HomeApp({ds}) {
  const ix = useMemo(() => makeIndex(ds), [ds]);
  const toast = useToast();
  const isMobile = useIsMobile(640);
  const [st, setSt] = useState(() => loadState(ix.OTT));
  const [status, setStatus] = useState('all');
  const [group, setGroup] = useState('all');
  const [scope, setScope] = useState('all');
  const [query, setQuery] = useState('');
  const [openId, setOpenId] = useState(null);
  const [shareMsg, setShareMsg] = useState('');
  const [shareBusy, setShareBusy] = useState(false);
  const [nativeOk, setNativeOk] = useState(false);
  const [imgTick, setImgTick] = useState(0);
  const [chapter, setChapter] = useState(0);

  const imgsRef = useRef({});
  const fontsPromise = useRef(null);
  const lastWork = useRef(null);
  const flashTimer = useRef(null);
  const touchStart = useRef(null);

  const top1 = ix.top1;
  const workById = ix.workById;

  useEffect(() => {
    try {
      localStorage.setItem(OTT_KEY_STORE, JSON.stringify(st.none ? ['none'] : st.otts));
    } catch (e) {
      /* ignore */
    }
  }, [st]);

  /* 이미지(로고·심볼) 미리 로드 — 캔버스에 그리려면 HTMLImageElement 가 필요하다 */
  useEffect(() => {
    const keys = ['__mark', ...ix.OTT, 'youtube'];
    let alive = true;
    keys.forEach((k) => {
      if (imgsRef.current[k]) return;
      const img = new Image();
      img.onload = () => {
        if (!alive) return;
        imgsRef.current[k] = img;
        setImgTick((t) => t + 1);
      };
      img.src = k === '__mark' ? 'assets/brand/mark.png' : logoUrl(k);
    });
    return () => {
      alive = false;
    };
  }, [ix]);

  const ensureFonts = useCallback(() => {
    if (fontsPromise.current) return fontsPromise.current;
    if (!document.fonts || !document.fonts.load) {
      fontsPromise.current = Promise.resolve();
      return fontsPromise.current;
    }
    const F = '"Pretendard", sans-serif';
    const jobs = [400, 500, 600, 700, 800].map((w) => document.fonts.load(`${w} 24px ${F}`, '가나다 ABC 123 못 봄').catch(() => {}));
    fontsPromise.current = Promise.all(jobs)
      .then(() => (document.fonts.ready ? document.fonts.ready.catch(() => {}) : null))
      .catch(() => {});
    return fontsPromise.current;
  }, []);

  /* ── 상태 계산 ── */
  const countsTop1 = useMemo(() => {
    let watch = 0,
      free = 0,
      miss = 0;
    top1.forEach((w) => {
      const c = stateOf(w, st, ix.OTT);
      if (c === 'on') watch++;
      else if (c === 'free') free++;
      else miss++;
    });
    return {watch, free, miss};
  }, [st, top1, ix]);

  /* ── 히어로 챕터 (01–09) — 호버/클릭/포커스로 히어로 스틸을 크로스페이드하고 캡션을 바꾼다 ── */
  const chapterSafe = Math.min(chapter, Math.max(0, top1.length - 1));
  const cw = top1[chapterSafe];
  const cp = cw ? primaryApp(cw) : null;
  const ci = cw ? info(cw, st, ds, ix) : null;
  const cBadgeVariant = ci && ci.cls === 'on' ? 'success' : 'neutral';
  const cBadgeLabel = !ci ? '' : ci.cls === 'on' ? '지금 볼 수 있어요' : ci.cls === 'free' ? '유튜브에서 무료' : ci.veil;
  const onChapOver = useCallback((e) => {
    const b = e.target && e.target.closest ? e.target.closest('[data-chapter]') : null;
    if (!b) return;
    const n = parseInt(b.getAttribute('data-chapter'), 10);
    if (!isNaN(n)) setChapter(n);
  }, []);

  /* ── 챕터 넘기기 — 데스크톱 ← → 키 · 모바일 좌우 스와이프 ── */
  const stepChapter = useCallback(
    (dir) => {
      const n = top1.length;
      if (!n) return;
      setChapter((c) => (c + dir + n) % n);
    },
    [top1.length]
  );

  useEffect(() => {
    const onKey = (e) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      if (openId) return;
      const t = e.target;
      if (t && t.closest && t.closest('input, textarea, select, button, a, [role="dialog"], [role="tablist"], [contenteditable="true"]')) return;
      const hero = document.getElementById('heroApp');
      if (!hero) return;
      const r = hero.getBoundingClientRect();
      if (r.bottom < 120 || r.top > window.innerHeight - 80) return;
      e.preventDefault();
      stepChapter(e.key === 'ArrowRight' ? 1 : -1);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [openId, stepChapter]);

  const onHeroTouchStart = useCallback((e) => {
    const t = e.touches && e.touches[0];
    if (!t) return;
    touchStart.current = {x: t.clientX, y: t.clientY, at: Date.now(), onControl: !!(e.target && e.target.closest && e.target.closest('button, a, input, [role="dialog"]'))};
  }, []);
  const onHeroTouchEnd = useCallback(
    (e) => {
      const s = touchStart.current;
      touchStart.current = null;
      if (!s || s.onControl) return;
      if (Date.now() - s.at > 700) return;
      const t = e.changedTouches && e.changedTouches[0];
      if (!t) return;
      const dx = t.clientX - s.x;
      const dy = t.clientY - s.y;
      if (Math.abs(dx) < 42 || Math.abs(dx) < Math.abs(dy) * 1.25) return;
      stepChapter(dx < 0 ? 1 : -1);
    },
    [stepChapter]
  );
  const weekHuman = useMemo(() => {
    const m = String(ds.meta.week_label || '').match(/(\d{4})-(\d+)주/);
    return m ? `${m[1]}년 ${m[2]}주차` : ds.meta.week_label;
  }, [ds]);
  const editionMd = useMemo(() => {
    const m = String(ds.meta.edition_date || '').match(/(\d+)월\s*(\d+)일/);
    return m ? `${m[1]}월 ${m[2]}일` : ds.meta.edition_date;
  }, [ds]);

  const inGroup = useCallback((w) => group === 'all' || primaryApp(w).group === group, [group]);
  const base = useMemo(() => (scope === 'top1' ? top1 : ds.works).filter(inGroup), [scope, group, top1, ds, inGroup]);
  const tabsCounts = useMemo(() => {
    const c = {all: base.length, watch: 0, miss: 0, free: 0};
    base.forEach((w) => {
      const s = stateOf(w, st, ix.OTT);
      if (s === 'on') c.watch++;
      else if (s === 'free') c.free++;
      else c.miss++;
    });
    return c;
  }, [base, st, ix]);

  const q = query.trim().toLowerCase();
  const visible = useMemo(() => {
    let list = base.filter((w) => {
      if (status === 'all') return true;
      const s = stateOf(w, st, ix.OTT);
      if (status === 'watch') return s === 'on';
      if (status === 'miss') return s === 'off';
      if (status === 'free') return s === 'free';
      return true;
    });
    if (q) list = list.filter((w) => String(w.title).toLowerCase().indexOf(q) >= 0 || String(w.tmdb_name || '').toLowerCase().indexOf(q) >= 0);
    const catIdx = (w) => ix.CAT_ORDER.indexOf(primaryApp(w).category);
    const sel = hasSelection(st);
    const ord = {on: 0, free: 1, off: 2};
    return list.slice().sort((a, b) => {
      if (sel) {
        const oa = ord[stateOf(a, st, ix.OTT)],
          ob = ord[stateOf(b, st, ix.OTT)];
        if (oa !== ob) return oa - ob;
      }
      if (scope === 'top1') return catIdx(a) - catIdx(b);
      const pa = primaryApp(a),
        pb = primaryApp(b);
      if (pa.rank !== pb.rank) return pa.rank - pb.rank;
      return catIdx(a) - catIdx(b);
    });
  }, [base, status, q, st, scope, ix]);

  /* ── 칩 값 ── */
  const chipValues = st.none ? ['none'] : st.otts.length ? st.otts : ['all'];
  const onChips = useCallback((vals) => {
    const arr = Array.isArray(vals) ? vals : [vals];
    const rest = arr.filter((k) => k !== 'all' && k !== 'none');
    if (rest.length) setSt({otts: rest, none: false});
    else if (arr.indexOf('none') >= 0) setSt({otts: [], none: true});
    else setSt({otts: [], none: false});
  }, []);

  const addOtt = useCallback((k) => {
    setSt((prev) => {
      const otts = prev.none ? [k] : prev.otts.indexOf(k) >= 0 ? prev.otts : [...prev.otts, k];
      return {otts, none: false};
    });
  }, []);
  const removeOtt = useCallback((k) => {
    setSt((prev) => ({otts: prev.otts.filter((x) => x !== k), none: false}));
  }, []);

  /* ── 화면 읽어 주기 + 목록 제목의 편수·범위(SSR 텍스트 노드) 갱신 ── */
  useEffect(() => {
    const sc = document.getElementById('listScope');
    if (sc) sc.textContent = scope === 'top1' ? '이번 주 1위' : '이번 주 1~5위';
    const lc = document.getElementById('listCount');
    if (lc) lc.textContent = `${visible.length}편`;
  }, [scope, visible.length]);

  useEffect(() => {
    const el = document.getElementById('srStatus');
    if (!el) return;
    const n = countsTop1;
    const tail = ` 목록에 ${visible.length}편 보임.`;
    let msg;
    if (st.none) msg = `구독 없음으로 선택했어요. 유튜브에서 무료로 볼 수 있는 1위 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else if (!st.otts.length) msg = `OTT 선택을 비웠어요. 국내 OTT 전체 기준으로 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else msg = `${st.otts.map((k) => ix.OTT_NAME[k]).join(', ')} 선택. 1위 ${top1.length}편 가운데 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    el.textContent = msg;
  }, [st, countsTop1, visible.length, top1.length, ix]);

  /* ── 애드원 계산기 ── */
  const marginal = useMemo(() => {
    const baseNone = st.none;
    const baseKeys = st.none ? [] : st.otts.slice();
    const watchedWith = (w, keys, none) => {
      if (none) return freeOffers(w).length > 0 || !!w.yt_free;
      if (!keys.length) return false;
      return ottOffers(w, ix.OTT).some((o) => keys.indexOf(o.ott) >= 0);
    };
    const baseWatched = top1.filter((w) => watchedWith(w, baseKeys, baseNone)).length;
    const active = {};
    baseKeys.forEach((k) => (active[k] = 1));
    const cands = ix.OTT.filter((k) => !active[k]).map((k) => {
      const gained = top1.filter((w) => !watchedWith(w, baseKeys, baseNone) && ottOffers(w, ix.OTT).some((o) => o.ott === k));
      const gainedAll = ds.works.filter((w) => ottOffers(w, ix.OTT).some((o) => o.ott === k) && !watchedWith(w, baseKeys, baseNone));
      return {key: k, name: ix.OTT_NAME[k], gained, gainedAll};
    });
    cands.sort((a, b) => b.gained.length - a.gained.length || b.gainedAll.length - a.gainedAll.length || ix.OTT.indexOf(a.key) - ix.OTT.indexOf(b.key));
    return {baseNone, baseKeys, baseWatched, cands};
  }, [st, top1, ds, ix]);

  const maxg = Math.max(1, ...marginal.cands.map((c) => c.gained.length));

  /* ── 히어로 판정 문장 ── */
  const verdict = useMemo(() => {
    const n = countsTop1;
    const total = top1.length;
    const big = st.none ? n.free : n.watch;
    const scopeLabel = st.none
      ? '구독 없음 · 유튜브 무료만'
      : st.otts.length
      ? st.otts.map((k) => ix.OTT_NAME[k]).join(' · ') + ' 기준'
      : '국내 OTT 전체 기준';
    const unit = st.none ? '편 무료로 볼 수 있어요' : '편 볼 수 있어요';
    let line;
    if (st.none) {
      line = n.free
        ? `유튜브에서 무료로 볼 수 있는 ${n.free}편 말고는 ${n.miss}편 모두 구독이 필요해요`
        : `구독 없이 볼 수 있는 1위가 없어요`;
    } else if (n.miss === 0) {
      line = n.free ? `${n.free}편은 유튜브에서 무료로 볼 수 있어요` : `${total}편 모두 볼 수 있어요`;
    } else {
      line = (n.free ? `${n.free}편은 유튜브에서 무료, ` : '') + `${n.miss}편은 볼 수 없어요`;
    }
    let hint = '';
    if (st.none) {
      const best = marginal.cands[0];
      hint = best && best.gained.length ? `${best.name}${objParticle(best.name)} 고르면 ${best.gained.length}편을 더 볼 수 있어요` : '';
    } else if (!st.otts.length) {
      hint = 'OTT를 고르면 그 OTT에서 볼 수 있는 편수를 바로 세어 드려요';
    } else if (n.miss === 0) {
      hint = '고른 OTT로 1위를 모두 볼 수 있어요';
    } else {
      const best = marginal.cands[0];
      hint = best && best.gained.length ? `${best.name}${objParticle(best.name)} 더하면 ${best.gained.length}편이 더 열려요` : '';
    }
    return {big, total, scopeLabel, unit, line, hint};
  }, [countsTop1, st, top1, marginal, ix]);

  const dockHint = st.none
    ? '구독 없음 — 유튜브에서 무료로 볼 수 있는 작품만 보여 드려요'
    : st.otts.length
    ? st.otts.map((k) => ix.OTT_NAME[k]).join(' · ') + ' 선택됨 · 다시 누르면 해제돼요'
    : '내 OTT를 눌러 보세요 — 여러 곳을 함께 골라도 돼요';

  const scrollToCard = useCallback((id) => {
    const el = document.querySelector(`#topGrid .card[data-work="${id}"]`);
    if (!el) return;
    const reduce = typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'center'});
    el.classList.remove('card--flash');
    // reflow so the animation can restart
    void el.offsetWidth;
    el.classList.add('card--flash');
    const frame = el.querySelector('.card__frame');
    if (frame) {
      try {
        frame.focus({preventScroll: true});
      } catch (e) {
        /* ignore */
      }
    }
    if (flashTimer.current) clearTimeout(flashTimer.current);
    flashTimer.current = setTimeout(() => el.classList.remove('card--flash'), 1900);
  }, []);

  /* ── 공유 카드 모델 ── */
  const shareModel = useMemo(() => {
    const rows = top1.map((w) => {
      const p = primaryApp(w);
      const i = info(w, st, ds, ix);
      return {title: w.title, cat: p.category_label.replace(/ (시리즈|프로그램)$/, ''), where: i.cls === 'off' ? i.veil : i.cls === 'free' ? '유튜브' : i.short, short: i.short, cls: i.cls, veil: i.veil, logos: i.logos};
    });
    let watch = 0,
      free = 0,
      miss = 0;
    rows.forEach((r) => {
      if (r.cls === 'on') watch++;
      else if (r.cls === 'free') free++;
      else miss++;
    });
    const namesByKey = {};
    st.otts.forEach((k) => (namesByKey[k] = ix.OTT_NAME[k]));
    let scopeText;
    if (st.none) scopeText = '구독 없음 · 유튜브 무료만';
    else if (!st.otts.length) scopeText = '국내 OTT 전체 기준';
    else scopeText = '내 OTT: ' + st.otts.map((k) => ix.OTT_NAME[k]).join(' · ');
    const siteEl = document.getElementById('sharecard');
    return {
      scope: scopeText, watch, free, miss, total: top1.length, rows,
      week: ds.meta.week_label, site: siteEl ? siteEl.getAttribute('data-site-url') || '' : '',
      names: st.otts.map((k) => ix.OTT_NAME[k]), namesByKey, scopeKeys: st.otts.slice(), none: st.none,
    };
  }, [st, top1, ds, ix]);

  /* 캔버스 그리기 — 상태·이미지·폰트 준비가 바뀔 때마다 다시 */
  useEffect(() => {
    const cv = document.getElementById('shareCanvas');
    if (!cv) return;
    let alive = true;
    ensureFonts().then(() => {
      if (!alive) return;
      drawShareCard(cv, shareModel, imgsRef.current);
    });
    return () => {
      alive = false;
    };
  }, [shareModel, imgTick, ensureFonts]);

  /* 공유(네이티브) 지원 여부 */
  useEffect(() => {
    if (!navigator.canShare) return;
    try {
      const probe = new File([new Blob(['x'], {type: 'image/png'})], 'probe.png', {type: 'image/png'});
      if (navigator.canShare({files: [probe]})) setNativeOk(true);
    } catch (e) {
      /* ignore */
    }
  }, []);

  const cardCopyText = (m) => {
    const lines = [];
    lines.push(`《1위인데, 못 봅니다》 ${m.week} — ${m.scope}`);
    lines.push(`${m.total}편 가운데 ${m.watch}편은 지금 볼 수 있어요` + (m.free ? ` · ${m.free}편은 유튜브에서 무료` : '') + (m.miss ? ` · ${m.miss}편은 볼 수 없어요` : ''));
    [
      ['지금 볼 수 있어요', 'on'],
      ['유튜브에서 무료', 'free'],
      ['볼 수 없어요', 'off'],
    ].forEach((g) => {
      const rs = m.rows.filter((r) => r.cls === g[1]);
      if (!rs.length) return;
      lines.push('');
      lines.push(`[${g[0]} ${rs.length}편]`);
      rs.forEach((r) => lines.push(`- ${r.title} · ${r.cat} · ${r.cls === 'off' ? r.veil || '볼 수 없어요' : r.where}`));
    });
    lines.push('');
    lines.push('출처: GenRank.com · OTT 정보: TMDB/JustWatch');
    if (m.site) lines.push('https://' + m.site + '/');
    return lines.join('\n');
  };

  const downloadCard = () => {
    const cv = document.getElementById('shareCanvas');
    if (shareBusy || !cv) return;
    setShareBusy(true);
    setShareMsg('카드를 만드는 중이에요…');
    ensureFonts().then(() => {
      drawShareCard(cv, shareModel, imgsRef.current);
      cv.toBlob((blob) => {
        setShareBusy(false);
        if (!blob) {
          setShareMsg('카드 저장에 실패했어요. 다시 한 번 눌러 주세요.');
          toast({body: '카드 저장에 실패했어요. 다시 한 번 눌러 주세요.', type: 'error'});
          return;
        }
        const m = shareModel;
        const tag = m.none ? 'none' : m.names.length ? m.scopeKeys.join('-') : 'all';
        const fname = `1위인데-못봅니다-${tag}.png`;
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.download = fname;
        a.href = url;
        document.body.appendChild(a);
        a.click();
        setShareMsg(`카드를 저장했어요 (${fname}).`);
        toast({body: `카드를 저장했어요 · ${fname}`});
        setTimeout(() => {
          URL.revokeObjectURL(url);
          if (a.parentNode) a.parentNode.removeChild(a);
        }, 1500);
      }, 'image/png');
    });
  };

  const copyCard = () => {
    const text = cardCopyText(shareModel);
    const done = (ok) => {
      setShareMsg(ok ? '결과를 복사했어요. 붙여넣어 공유해 보세요.' : '복사가 막혔어요. 카드 저장하기를 눌러 주세요.');
      toast({body: ok ? '결과를 복사했어요' : '복사가 막혔어요 — 카드로 저장해 주세요', type: ok ? 'info' : 'error'});
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => done(true), () => done(false));
    } else done(false);
  };

  const nativeShare = () => {
    const cv = document.getElementById('shareCanvas');
    if (!cv) return;
    ensureFonts().then(() => {
      drawShareCard(cv, shareModel, imgsRef.current);
      cv.toBlob((blob) => {
        if (!blob) return;
        const f = new File([blob], '1위인데-못봅니다.png', {type: 'image/png'});
        navigator.share({files: [f], text: cardCopyText(shareModel)}).catch(() => {});
      }, 'image/png');
    });
  };

  /* ── 드로어 ── */
  const openWork = openId ? workById[openId] : null;
  if (openWork) lastWork.current = openWork;
  const shownWork = openWork || lastWork.current;

  useEffect(() => {
    const els = Array.from(document.querySelectorAll('body > header, body > main, body > footer'));
    if (openId) {
      els.forEach((el) => {
        try {
          el.inert = true;
        } catch (e) {
          /* ignore */
        }
        el.setAttribute('aria-hidden', 'true');
      });
      const t = setTimeout(() => {
        const b = document.getElementById('drawerClose');
        if (b && !isMobile) b.focus();
      }, 60);
      return () => clearTimeout(t);
    }
    els.forEach((el) => {
      try {
        el.inert = false;
      } catch (e) {
        /* ignore */
      }
      el.removeAttribute('aria-hidden');
    });
  }, [openId, isMobile]);

  const resetFilters = () => {
    setStatus('all');
    setGroup('all');
    setQuery('');
  };

  /* ── 목록 빈 상태 ── */
  const emptyInfo = useMemo(() => {
    if (visible.length) return null;
    const names = st.otts.map((k) => ix.OTT_NAME[k]);
    let title, txt;
    if (st.otts.length && status === 'watch') {
      title = names.join(' · ') + '에서는 이 조건의 작품을 지금 볼 수 없어요';
      txt = 'OTT를 바꾸거나 범위를 넓혀 보세요.';
    } else if (st.otts.length && status === 'miss') {
      title = names.join(' · ') + '에서 볼 수 없는 작품이 없어요';
      txt = '고른 OTT만으로 이 조건을 모두 볼 수 있어요.';
    } else if (st.none && status === 'watch') {
      title = '구독 없이 볼 수 있는 1위가 없어요';
      txt = '구독이 없으면 유료 작품은 볼 수 없어요. ‘유튜브 무료’에서 무료로 볼 수 있는 작품을 확인해 보세요.';
    } else if (q) {
      title = `「${query.trim()}」에 맞는 작품이 없어요`;
      txt = '제목을 다르게 입력하거나 검색어를 지워 보세요.';
    } else {
      title = '이 조건에 맞는 작품이 없어요';
      txt = '상태나 분야를 “전체”로 돌려 보세요.';
    }
    const fb = scope === 'top1' && status === 'watch' && st.otts.length
      ? ds.works
          .filter((w) => primaryApp(w).rank !== 1 && (group === 'all' || primaryApp(w).group === group) && ottOffers(w, ix.OTT).some((o) => st.otts.indexOf(o.ott) >= 0))
          .sort((a, b) => primaryApp(a).rank - primaryApp(b).rank)
          .slice(0, 6)
          .map((w) => {
            const p = primaryApp(w);
            const o = ottOffers(w, ix.OTT).filter((x) => st.otts.indexOf(x.ott) >= 0)[0];
            return {w, p, ottName: ix.OTT_NAME[o.ott] || o.ott};
          })
      : [];
    return {kicker: st.none ? '구독 없음' : names.length ? names.join(' · ') : 'OTT 미선택', title, txt, fb};
  }, [visible.length, st, status, scope, group, q, query, ds, ix]);

  const listSegEl = document.getElementById('listSeg');
  const listFiltersEl = document.getElementById('listFilters');
  const allGridEl = document.getElementById('allGrid');
  const emptySlotEl = document.getElementById('emptySlot');
  const addOneEl = document.getElementById('addOneApp');
  const shareAppEl = document.getElementById('shareApp');

  return (
    <>
      <div className="hero__stage" onTouchStart={onHeroTouchStart} onTouchEnd={onHeroTouchEnd} data-swipe="chapter">
        <div className="hero__backs" aria-hidden="true">
          {top1.map((w, i) =>
            w.backdrop ? (
              <figure key={w.id} className={'hero__back' + (i === chapterSafe ? ' is-on' : '')} data-chapter={i}>
                <img
                  src={w.backdrop}
                  alt=""
                  width="1280"
                  height="720"
                  loading={Math.abs(i - chapterSafe) <= 1 ? 'eager' : 'lazy'}
                  decoding="async"
                  fetchPriority={i === chapterSafe ? 'high' : Math.abs(i - chapterSafe) === 1 ? 'auto' : 'low'}
                />
              </figure>
            ) : null
          )}
        </div>
        <div className="hero__veil" aria-hidden="true" />
        <div className="wrap hero__in">
          <div className="hero__mast">
            <p className="hero__eyebrow">
              <span><b>{weekHuman}</b></span>
              <span>AI 6곳의 1위</span>
              <span>{editionMd} 기준</span>
            </p>
            <h1 className="hero__h1" id="h1">AI 6곳이 1위로 꼽은 {top1.length}편</h1>
            <p className="hero__sub">AI 6곳에 같은 질문을 던져 모은 이번 주 1위예요. <b>내가 구독하는 OTT</b>로 몇 편이나 볼 수 있을까요?</p>
          </div>
          <div className="hero__foot">
            <div className="verdict">
              <p className="verdict__kicker">
                <StatusDot variant={st.otts.length && countsTop1.watch ? 'success' : st.none ? 'warning' : 'success'} label="지금 기준" />
                <span id="verdictScope">{verdict.scopeLabel}</span>
                <Popover
                  label="편수 세는 방법"
                  placement="below"
                  alignment="start"
                  content={
                    <div className="pinfo">
                      <p className="pinfo__t">이 숫자는 이렇게 세요</p>
                      <ul className="pinfo__list">
                        <li><b>볼 수 있어요</b> — 내 OTT 구독으로 바로 볼 수 있는 1위</li>
                        <li><b>유튜브 무료</b> — 구독 없이도 유튜브에서 무료로 볼 수 있는 1위</li>
                        <li><b>볼 수 없어요</b> — 내 OTT에는 없는 1위. 카드 아래 마크로 어디에 있는지 알려 드려요</li>
                      </ul>
                      <p className="pinfo__n">시청 정보는 {ds.meta.availability_verified_at} 확인 기준이에요.</p>
                    </div>
                  }
                >
                  <button type="button" className="verdict__info" aria-label="편수 세는 방법 보기">?</button>
                </Popover>
              </p>
              <p className="verdict__num" id="liveCount" aria-live="polite" aria-atomic="true">
                <span className="verdict__big tabular" id="verdictBig" key={verdict.big}>{verdict.big}</span>
                <span className="verdict__of tabular">
                  / <span id="verdictTotal">{verdict.total}</span>
                </span>
                <span className="verdict__unit" id="verdictUnit">{verdict.unit}</span>
              </p>
              <p className="verdict__line swap" id="verdictLine" key={`line-${verdict.line}`}>{verdict.line}</p>
              <p className="verdict__hint swap" id="verdictHint" key={`hint-${verdict.hint}`}>{verdict.hint}</p>
              <p className="verdict__legend">
                <Tooltip content="내 OTT에서 지금 바로 볼 수 있어요">
                  <span className="lg lg--on" tabIndex={0}><i></i>볼 수 있어요 <b key={`w-${countsTop1.watch}`} className="npop">{countsTop1.watch}</b></span>
                </Tooltip>
                <Tooltip content="구독 없이 유튜브에서 무료로 볼 수 있어요">
                  <span className="lg lg--free" tabIndex={0}><i></i>유튜브 무료 <b key={`f-${countsTop1.free}`} className="npop">{countsTop1.free}</b></span>
                </Tooltip>
                <Tooltip content="내 OTT에는 없어요. 다른 OTT에 있으면 카드 아래 마크로 알려 드려요">
                  <span className="lg lg--off" tabIndex={0}><i></i>볼 수 없어요 <b key={`m-${countsTop1.miss}`} className="npop">{countsTop1.miss}</b></span>
                </Tooltip>
              </p>
            </div>
            <div className="chapter">
              <div className="chapter__cap" key={chapterSafe}>
                <p className="chapter__kicker">
                  <span className="chapter__pos">
                    <span className="chapter__no">{String(chapterSafe + 1).padStart(2, '0')}</span> / {String(top1.length).padStart(2, '0')}
                  </span>{' '}
                  <span aria-hidden="true">·</span> {cp ? catTag(cp.category) : ''} 1위
                </p>
                <p className="chapter__title">{cw.title}</p>
                <p className="chapter__verdict">
                  <Badge variant={cBadgeVariant} label={cBadgeLabel} />
                  <span>{ci.where}</span>
                </p>
                <div className="chapter__acts">
                  <Button variant="secondary" size="sm" label={`「${cw.title}」 포스터로 가기`} onClick={() => scrollToCard(cw.id)}>
                    포스터로 보기 →
                  </Button>
                </div>
              </div>
              <div className="chapter__switch" id="chapterSwitch" onMouseOver={onChapOver} onFocusCapture={onChapOver}>
                <ToggleButtonGroup
                  label={`1위 ${top1.length}편 히어로 스틸 바꾸기`}
                  type="single"
                  value={String(chapterSafe)}
                  onChange={(v) => {
                    if (v != null) setChapter(parseInt(v, 10));
                  }}
                  size="sm"
                >
                  {top1.map((w, i) => (
                    <Tooltip
                      key={w.id}
                      content={`${w.title} · ${catTag(primaryApp(w).category)} 1위`}
                      placement="below"
                      alignment="center"
                      delay={140}
                      hideDelay={60}
                    >
                      <ToggleButton
                        value={String(i)}
                        data-chapter={i}
                        data-no={String(i + 1).padStart(2, '0')}
                        className={'chap-opt' + (i < chapterSafe ? ' is-past' : '')}
                        label={`${String(i + 1).padStart(2, '0')} ${w.title} 스틸 보기`}
                      >
                        <span className="chap" aria-hidden="true">
                          <span className="chap__bar" />
                          <span className="chap__no">{String(i + 1).padStart(2, '0')}</span>
                        </span>
                      </ToggleButton>
                    </Tooltip>
                  ))}
                </ToggleButtonGroup>
              </div>
            </div>
          </div>
        </div>
        <p className="sr-only" id="chapterStatus" aria-live="polite">
          {cw ? `챕터 ${String(chapterSafe + 1).padStart(2, '0')} / ${String(top1.length).padStart(2, '0')} · ${cw.title}` : ''}
        </p>
      </div>

      <div className="wrap hero__lower">
        <div className="dock-wrap">
          <p className={'dock__hint' + (!st.otts.length && !st.none ? ' dock__hint--cta' : '')} id="dockHint">
            {!st.otts.length && !st.none ? <span className="dock__hintdot" aria-hidden="true" /> : null}
            {dockHint}
          </p>
          <div className="dock">
            <div className="chips" id="ottChips">
              <ToggleButtonGroup label="내 OTT 선택" type="multiple" value={chipValues} onChange={onChips} size="sm">
                <ToggleButton value="all" label="전체" tooltip="모든 OTT 기준으로 보기">
                  전체
                </ToggleButton>
                {ix.OTT.map((k) => (
                  <ToggleButton key={k} value={k} label={ix.OTT_NAME[k]} tooltip={`${ix.OTT_NAME[k]}에서 볼 수 있는 작품만 밝게 (여러 곳 함께 선택 가능)`}>
                    <span className="chip-in">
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
        </div>

        <ol className="pgrid" id="topGrid" aria-label={`이번 주 AI 6곳이 꼽은 1위 ${top1.length}편 포스터`}>
          {top1.map((w) => (
            <Card key={w.id} w={w} i={info(w, st, ds, ix)} showRank={false} onOpen={setOpenId} />
          ))}
        </ol>
      </div>

      {listSegEl &&
        createPortal(
          <SegmentedControl label="범위" value={scope} onChange={setScope} size="sm">
            <SegmentedControlItem value="all" label={`${ds.works.length}편 전체`} />
            <SegmentedControlItem value="top1" label={`1위 ${top1.length}편만`} />
          </SegmentedControl>,
          listSegEl
        )}

      {listFiltersEl &&
        createPortal(
          <>
            <div className="filters__group" role="group" aria-label="상태">
              <SegmentedControl label="상태" value={status} onChange={setStatus} size="sm">
                <SegmentedControlItem value="all" label={`전체 ${tabsCounts.all}`} />
                <SegmentedControlItem value="watch" label={`볼 수 있어요 ${tabsCounts.watch}`} />
                <SegmentedControlItem value="free" label={`유튜브 무료 ${tabsCounts.free}`} />
                <SegmentedControlItem value="miss" label={`볼 수 없어요 ${tabsCounts.miss}`} />
              </SegmentedControl>
            </div>
            <div className="filters__group" role="group" aria-label="분야">
              <SegmentedControl label="분야" value={group} onChange={setGroup} size="sm">
                <SegmentedControlItem value="all" label="전체" />
                {ds.groups.map((g) => (
                  <SegmentedControlItem key={g.key} value={g.key} label={g.label} />
                ))}
              </SegmentedControl>
            </div>
            <div className="filters__search">
              <TextInput label="제목으로 찾기" isLabelHidden type="search" size="sm" placeholder="제목으로 찾기" value={query} onChange={setQuery} />
            </div>
          </>,
          listFiltersEl
        )}

      {allGridEl &&
        createPortal(
          visible.map((w) => <Card key={w.id} w={w} i={info(w, st, ds, ix)} showRank onOpen={setOpenId} />),
          allGridEl
        )}

      {emptySlotEl &&
        createPortal(
          emptyInfo ? (
            <div className="empty" id="empty">
              <p className="empty__kicker">{emptyInfo.kicker}</p>
              <p className="empty__title">{emptyInfo.title}</p>
              <p className="empty__txt">{emptyInfo.txt}</p>
              <div className="empty__actions">
                {emptyInfo.fb.length ? (
                  <Button
                    variant="primary"
                    size="sm"
                    label={`1~5위 ${emptyInfo.fb.length}편 보기`}
                    onClick={() => {
                      setScope('all');
                      setStatus('watch');
                    }}
                  >
                    1~5위 {emptyInfo.fb.length}편 보기
                  </Button>
                ) : null}
                <Button variant="secondary" size="sm" label="조건 지우기" onClick={resetFilters}>
                  조건 지우기
                </Button>
              </div>
              {emptyInfo.fb.length ? (
                <>
                  <p className="empty__sub">대신 2~5위 가운데 지금 볼 수 있는 작품 — {emptyInfo.fb.length}편</p>
                  <ul className="fallback">
                    {emptyInfo.fb.map(({w, p, ottName}) => (
                      <li key={w.id}>
                        <a className="fallback__name" href={`w/${w.id}/index.html`}>
                          {w.title}
                        </a>
                        <span className="fallback__meta">
                          {p.category_label} {p.rank}위 · {ottName}
                        </span>
                      </li>
                    ))}
                  </ul>
                </>
              ) : null}
            </div>
          ) : null,
          emptySlotEl
        )}

      {addOneEl &&
        createPortal(
          <div className="marginal__board">
            <div className="marginal__now">
              <span className="marginal__nowk">지금 내 OTT</span>
              <div className="marginal__chips" id="addOneNow">
                {st.none ? (
                  <span className="marginal__nochip">구독 없음 — 유튜브에서 무료로 볼 수 있는 작품만</span>
                ) : marginal.baseKeys.length === 0 ? (
                  <span className="marginal__nochip">아직 고른 OTT가 없어요</span>
                ) : (
                  marginal.baseKeys.map((k) => (
                    <Button
                      key={k}
                      className="mchip"
                      size="sm"
                      variant="primary"
                      label={`${ix.OTT_NAME[k]} 빼기`}
                      icon={<OttMark k={k} size={14} className="mchip__logo" />}
                      endContent={<span aria-hidden="true">×</span>}
                      onClick={() => removeOtt(k)}
                      data-rm-ott={k}
                    >
                      {ix.OTT_NAME[k]}
                    </Button>
                  ))
                )}
              </div>
              <span className="marginal__count" id="addOneCount">
                {marginal.baseNone
                  ? `유튜브에서 무료로 볼 수 있는 1위 ${marginal.baseWatched}편`
                  : !marginal.baseKeys.length
                  ? '아래에서 OTT를 하나 고르거나, 둘러보고 싶은 OTT를 눌러 보세요'
                  : `지금 1위 ${marginal.baseWatched}편 볼 수 있어요 · ${top1.length - marginal.baseWatched}편은 볼 수 없어요`}
              </span>
            </div>
            {marginal.cands.length ? (
              <ol className="mrows" id="addOneList">
                {marginal.cands.map((c) => {
                  const g = c.gained.length;
                  const pct = Math.round((100 * g) / (maxg || 1));
                  const gainedTitles = c.gained.map((w) => w.title);
                  const newTxt = g ? gainedTitles.slice(0, 2).join(' · ') + (g > 2 ? ` 외 ${g - 2}편` : '') : '새로 볼 수 있는 작품이 없어요';
                  return (
                    <li className="mrow" key={c.key}>
                      <button
                        className={'mrow__btn' + (g ? '' : ' mrow__btn--zero')}
                        type="button"
                        data-add-ott={c.key}
                        aria-pressed="false"
                        aria-label={`${c.name} 추가하고 비교 — 1위 중 ${g}편이 새로 열려요, 1~5위는 ${c.gainedAll.length}편`}
                        onClick={() => addOtt(c.key)}
                      >
                        <span className="mrow__name">
                          <OttMark k={c.key} size={16} className="ottmark--row" />
                          <span>{c.name}</span>
                        </span>
                        <span className="mrow__gain">
                          <span className="mrow__delta">
                            <b>+{g}</b>편 열려요
                          </span>
                          <small>1~5위는 +{c.gainedAll.length}편</small>
                        </span>
                        <span className="mrow__new">
                          {c.gained.some((w) => w.poster) ? (
                            <span className="mrow__thumbs" aria-hidden="true">
                              {c.gained
                                .filter((w) => w.poster)
                                .slice(0, 3)
                                .map((w) => (
                                  <img key={w.id} className="mrow__thumb" src={w.poster} alt="" width="36" height="54" loading="lazy" decoding="async" />
                                ))}
                            </span>
                          ) : null}
                          <span className="mrow__newtxt">{newTxt}</span>
                        </span>
                        <span className="mrow__cta" aria-hidden="true">
                          추가하고 비교
                        </span>
                      </button>
                      <div className="mrow__bar">
                        <ProgressBar value={pct} max={100} label={`${c.name}: 새로 열리는 1위 ${g}편`} isLabelHidden variant="accent" />
                      </div>
                    </li>
                  );
                })}
              </ol>
            ) : (
              <p className="marginal__empty" id="addOneEmpty">
                OTT 7곳을 모두 골랐어요 — 이번 주 1위 {top1.length}편 가운데 {marginal.baseWatched}편을 볼 수 있어요.
              </p>
            )}
          </div>,
          addOneEl
        )}

      {shareAppEl &&
        createPortal(
          <div className="share__in">
            <div className="share__prev">
              <canvas className="share__canvas" id="shareCanvas" width="1080" height="1350" role="img" aria-label="내 OTT 결과를 담은 공유 카드 미리보기" />
            </div>
            <div className="share__body">
              <p className="eyebrow">결과 저장</p>
              <h2 className="sec__title" id="shareTitle">
                이 결과를 한 장으로 저장해요
              </h2>
              <p className="share__line" id="shareLine">
                <span className="share__scope">{shareModel.scope}</span> {shareModel.total}편 가운데{' '}
                <strong>{shareModel.watch}편은 지금 볼 수 있고</strong>
                {shareModel.free ? `, ${shareModel.free}편은 유튜브에서 무료` : ''}
                {shareModel.miss ? ` · ${shareModel.miss}편은 볼 수 없어요` : ''} — OTT를 고르면 ‘내 OTT: 넷플릭스’처럼 바로 바뀌어요.
              </p>
              <div className="share__acts">
                <Button id="shareSave" variant="primary" label="카드 저장하기 PNG 1080×1350" onClick={downloadCard} isLoading={shareBusy}>
                  카드 저장하기 <span>PNG 1080×1350</span>
                </Button>
                <Button id="shareCopy" variant="secondary" label="결과 복사" onClick={copyCard}>
                  결과 복사
                </Button>
                {nativeOk ? (
                  <Button id="shareNative" variant="secondary" label="공유하기" onClick={nativeShare}>
                    공유하기
                  </Button>
                ) : null}
              </div>
              <p className="share__status" id="shareStatus" role="status" aria-live="polite">
                {shareMsg}
              </p>
            </div>
          </div>,
          shareAppEl
        )}

      {isMobile ? (
        <BottomSheet
          isOpen={!!openWork}
          onOpenChange={(o) => {
            if (!o) setOpenId(null);
          }}
          label={shownWork ? `${shownWork.title} 상세` : '작품 상세'}
          height="tall"
          padding={0}
        >
          {shownWork ? <DrawerContent w={shownWork} ds={ds} ix={ix} st={st} onClose={() => setOpenId(null)} sheet /> : null}
        </BottomSheet>
      ) : (
        <Drawer
          isOpen={!!openWork}
          onOpenChange={(o) => {
            if (!o) setOpenId(null);
          }}
          label={shownWork ? `${shownWork.title} 상세` : '작품 상세'}
          width={520}
          padding={0}
        >
          {shownWork ? <DrawerContent w={shownWork} ds={ds} ix={ix} st={st} onClose={() => setOpenId(null)} /> : null}
        </Drawer>
      )}
    </>
  );
}
