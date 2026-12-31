import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {createPortal} from 'react-dom';
import {ToggleButton, ToggleButtonGroup} from '@astryxdesign/core/ToggleButton';
import {SegmentedControl, SegmentedControlItem} from '@astryxdesign/core/SegmentedControl';
import {TextInput} from '@astryxdesign/core/TextInput';
import {Button} from '@astryxdesign/core/Button';
import {Badge} from '@astryxdesign/core/Badge';
import {Drawer} from '@astryxdesign/core/Drawer';
import {BottomSheet} from '@astryxdesign/core/BottomSheet';
import {StatusDot} from '@astryxdesign/core/StatusDot';
import {ProgressBar} from '@astryxdesign/core/ProgressBar';
import {HoverCard} from '@astryxdesign/core/HoverCard';
import {Popover} from '@astryxdesign/core/Popover';

import {
  OTT_KEY_STORE, WATCHED_KEY_STORE, WISH_KEY_STORE, makeIndex, primaryApp, ottOffers, freeOffers, ottNames,
  stateOf, hasSelection, info, altKicker, catTag, objParticle, topicParticle, roParticle,
  watchInfo, matchesQuery, stateCounts, top1Stats, mentionGap, mentionVerdict, isSearchUrl, isDirectUrl, classicReason,
  isRecentWork, altRecommendations,
} from './logic.js';
import {OttMark} from './Logos.jsx';
import {computeReceipt, won, fmtPct} from './receipt.js';
import {computeViral} from './viral.js';
import PRICING from './ott_pricing.json';

const SVG_PLAY = (
  <svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">
    <path d="M2 1l9 5-9 5z" />
  </svg>
);

/* v9 — 홈 첫 줄 + 상황 스위치 (scripts/build_site.py MOMENTS 와 같은 문장) */
const MOMENTS = [
  {key: 'pay', label: '결제 직전 30초', text: 'OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요.'},
  {key: 'cancel', label: '구독 해지 전', text: '구독 해지 버튼 누르기 전 — 이 OTT로 AI 1위가 몇 편 볼 수 있는지 30초 만에 세어 보세요.'},
  {key: 'friday', label: '금요일 밤', text: '금요일 밤 9시 — AI 6곳 1위 9편 가운데 내 OTT에서 지금 볼 수 있는 것만 골라 드려요.'},
];

/* v7.2 — URL 쿼리(?ott=netflix,tving · ?ott=disneyplus · ?ott=none) → 상태. 쿼리가 있으면 저장값보다 우선. */
function queryState(OTT) {
  try {
    const sp = new URLSearchParams(window.location.search);
    const raw = sp.get('ott');
    if (raw == null) return null;
    const parts = raw.split(',').map((s) => s.trim()).filter(Boolean);
    if (!parts.length) return null;
    if (parts.length === 1 && parts[0] === 'none') return {otts: [], none: true};
    const valid = parts.filter((k) => OTT.indexOf(k) >= 0).filter((k, i, a) => a.indexOf(k) === i);
    if (valid.length) return {otts: valid, none: false};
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

function loadState(OTT) {
  const fromQuery = queryState(OTT);
  if (fromQuery) return fromQuery;
  try {
    const saved = JSON.parse(localStorage.getItem(OTT_KEY_STORE) || '[]');
    if (Array.isArray(saved)) {
      if (saved.indexOf('none') >= 0) return {otts: [], none: true};
      const valid = saved.filter((k) => OTT.indexOf(k) >= 0);
      if (valid.length) return {otts: valid, none: false};
      return {otts: [], none: false};
    }
  } catch (e) {
    /* ignore */
  }
  return {otts: [], none: false};
}

function loadIds(key) {
  try {
    const v = JSON.parse(localStorage.getItem(key) || '[]');
    return Array.isArray(v) ? v.filter((x) => typeof x === 'string') : [];
  } catch (e) {
    return [];
  }
}

function saveIds(key, ids) {
  try {
    localStorage.setItem(key, JSON.stringify(ids));
  } catch (e) {
    /* ignore */
  }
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

function minCover(works, OTT) {
  const need = works.filter((w) => (w.ott_keys || []).length);
  let best = null;
  for (let mask = 1; mask < 1 << OTT.length; mask++) {
    const keys = OTT.filter((_, i) => mask & (1 << i));
    if (best && keys.length >= best.length) continue;
    if (need.every((w) => w.ott_keys.some((k) => keys.indexOf(k) >= 0))) best = keys;
  }
  return best || [];
}

/* ── v7 포스터 카드 — 16:10 크롭 포스터 위에 순위·상태 배지와 제목·OTT 한 줄 ── */
/* 포스터(2:3)를 16:10 창에 자를 때 제목·인물이 살아남는 위치(실제 포스터를 보고 고른 값). */
const POSTER_POS = {
  'hometown-cha-cha-cha': '50% 22%',
  'breaking-bad': '50% 25%',
  friends: '50% 5%',
  unnatural: '50% 44%',
  'fma-brotherhood': '50% 22%',
  'i-am-solo': '50% 46%',
  pinggyego: '50% 54%',
  'our-planet': '50% 3%',
  'running-man': '50% 24%',
};
const posterPos = (w) => POSTER_POS[w.id] || '50% 25%';

/* v12.1 — 모바일 카드(2열 · 170px 이하)에서 「시리즈」 접미만 숨겨 「분야 · 연도」가 우하단 ↗ 원에 닿지 않게 한다.
   DOM 텍스트는 데스크톱과 똑같이 「애니메이션 시리즈」 그대로 두고, CSS(.pcard__catsuf)가 모바일에서만 접미를 감춘다. */
function catLabelParts(label) {
  const s = String(label || '');
  const m = /^(.*)(\s시리즈)$/.exec(s);
  return m ? {base: m[1], suffix: m[2]} : {base: s, suffix: ''};
}

function PosterCard({w, rank, st, ix, onOpen, eager = false, watched = false, wished = false}) {
  const p = primaryApp(w);
  const wi = watchInfo(w, st, ix);
  const aria = `${w.title} — ${p.category_label} ${p.rank}위 · ${wi.where}${watched ? ' · 봤어요' : ''}${wished ? ' · 찜' : ''} · 자세히 보기`;
  const searchLink = isSearchUrl(wi.href);
  const goName = wi.actName || wi.short;
  /* v8 — 직통 재생 URL 이 없으면 「검색 열기」로 정직하게 표기 */
  const goVerb = isDirectUrl(wi.href) ? '바로보기' : '검색 열기';
  const linkTitle = searchLink ? `${goName} 검색 결과 페이지로 이동` : `${goName}에서 작품 페이지 열기`;
  const linkAria = searchLink ? `${goName}에서 검색 열기` : `${goName}에서 바로보기`;
  const availInner = (
    <>
      <span className={`pcard__dot pcard__dot--${wi.cls}`} aria-hidden="true" />
      <span className="pcard__where">{wi.where}</span>
    </>
  );
  return (
    <li className={`pcard pcard--${wi.cls}${watched ? ' pcard--watched' : ''}${wished ? ' pcard--wish' : ''}`} data-work={w.id} data-rank={p.rank} data-group={p.group} data-cat={p.category}>
      <div className="pcard__media">
        {w.poster ? (
          <img
            className="pcard__img"
            src={w.poster}
            alt={`「${w.title}」 포스터`}
            width="500"
            height="750"
            style={{objectPosition: posterPos(w)}}
            loading={eager ? 'eager' : 'lazy'}
            decoding="async"
            fetchPriority={eager ? 'high' : undefined}
          />
        ) : (
          <span className="pcard__imgalt" aria-hidden="true">
            {altKicker(w)}
          </span>
        )}
        <span className="pcard__rank tabular" aria-hidden="true">
          {String(rank).padStart(2, '0')}
        </span>
        {wi.cls === 'free' ? <span className="pcard__badge pcard__badge--free">무료</span> : null}
        {wi.cls === 'off' ? <span className="pcard__badge pcard__badge--off">못 봄</span> : null}
        {watched || wished ? (
          <span className="pcard__flags" aria-hidden="true">
            {watched ? (
              <span className="pcard__done" data-flag="watched">
                <svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true" focusable="false">
                  <path d="M2.2 6.2l2.5 2.5 5-5.4" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
                봤음
              </span>
            ) : null}
            {wished ? (
              <span className="pcard__wishflag" data-flag="wish">
                <i aria-hidden="true" />찜
              </span>
            ) : null}
          </span>
        ) : null}
        <span className="pcard__scrim" aria-hidden="true" />
        <button
          className="pcard__open"
          type="button"
          data-open={w.id}
          data-href={`w/${w.id}/index.html`}
          aria-haspopup="dialog"
          aria-controls="drawer"
          aria-label={aria}
          onClick={() => onOpen(w.id)}
        />
        <div className="pcard__info">
          <p className="pcard__title">{w.title}</p>
          <p className="pcard__meta">
            <a className="pcard__cat" href={`c/${p.category}/index.html`}>
              {catLabelParts(p.category_label).base}
              {catLabelParts(p.category_label).suffix ? <span className="pcard__catsuf">{catLabelParts(p.category_label).suffix}</span> : null}
            </a>
            {w.year ? (
              <>
                <i className="pcard__sep" aria-hidden="true">
                  ·
                </i>
                <span className="pcard__year">{w.year}</span>
              </>
            ) : null}
            {w.note ? (
              <>
                <i className="pcard__sep" aria-hidden="true">
                  ·
                </i>
                <span className="pcard__note">{w.note}</span>
              </>
            ) : null}
          </p>
          <p className="pcard__avail">
            {wi.cls === 'free' ? (
              <HoverCard
                placement="above"
                alignment="start"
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
                <span className="pcard__availin" tabIndex={0}>
                  {availInner}
                </span>
              </HoverCard>
            ) : (
              <span className="pcard__availin">{availInner}</span>
            )}
            {wi.actKind !== 'off' ? (
              <a
                className={'pcard__go' + (wi.actKind === 'free' ? ' pcard__go--free' : '')}
                href={wi.href}
                target="_blank"
                rel="noopener noreferrer"
                title={linkTitle}
                aria-label={`${w.title} — ${linkAria}`}
              >
                <span className="pcard__gotext">{goVerb}</span> <span aria-hidden="true">↗</span>
              </a>
            ) : null}
          </p>
        </div>
      </div>
    </li>
  );
}

/* ── v6 컴팩트 행 — 44×64 포스터 썸네일 · 제목 · 상태 점 + OTT 마크 · 1탭 바로보기 ── */
function Row({w, rank, st, ix, onOpen, eager = false, showCatRank = false, watched = false, wished = false, onToggleWatched, onToggleWish}) {
  const p = primaryApp(w);
  const wi = watchInfo(w, st, ix);
  /* v6.3 — 행 우측은 상태 점 + 텍스트 한 가지만. 마크와 텍스트를 두 번 나열하던 중복을 없앴다. */
  const aria = `${w.title} — ${p.category_label} ${p.rank}위 · ${wi.where} · 자세히 보기`;
  /* v6.1 — 시청 버튼 링크는 OTT 검색 결과 페이지다(딥링크 없음). 제목·aria 로 정직하게 안내한다. */
  const searchLink = isSearchUrl(wi.href);
  const linkTitle = searchLink ? `${wi.short} 검색 결과 페이지로 이동` : `${wi.short}에서 작품 페이지 열기`;
  const linkAria = searchLink
    ? wi.actKind === 'free'
      ? '유튜브에서 검색 열기'
      : wi.short + '에서 검색 열기'
    : wi.actKind === 'free'
    ? '유튜브에서 무료로 보기'
    : wi.short + '에서 바로보기';
  const openBtn = (cls, children, extra) =>
    onOpen ? (
      <button
        className={cls}
        type="button"
        data-open={w.id}
        data-href={`w/${w.id}/index.html`}
        aria-haspopup="dialog"
        aria-controls="drawer"
        onClick={() => onOpen(w.id)}
        {...extra}
      >
        {children}
      </button>
    ) : (
      <a className={cls} href={`w/${w.id}/index.html`} {...extra}>
        {children}
      </a>
    );

  const availInner = (
    <>
      <span className={`row__dot row__dot--${wi.cls}`} aria-hidden="true" />
      <span className="row__where">{wi.where}</span>
    </>
  );

  return (
    <li className={`row row--${wi.cls}${watched ? ' row--watched' : ''}${wished ? ' row--wish' : ''}`} data-work={w.id} data-rank={p.rank} data-group={p.group} data-cat={p.category}>
      <span className="row__rank tabular" aria-hidden="true">
        {String(rank).padStart(2, '0')}
      </span>
      {openBtn(
        'row__poster',
        w.poster ? (
          <img
            className="row__img"
            src={w.poster}
            alt={`「${w.title}」 포스터`}
            width="88"
            height="128"
            loading={eager ? 'eager' : 'lazy'}
            decoding="async"
            fetchPriority={eager ? 'high' : undefined}
          />
        ) : (
          <span className="row__imgalt" aria-hidden="true">
            {altKicker(w)}
          </span>
        ),
        {'aria-label': aria}
      )}
      <div className="row__main">
        {openBtn('row__title', w.title, {})}
        <p className="row__meta">
          <a className="row__cat" href={`c/${p.category}/index.html`}>
            {showCatRank ? `${p.category_label} ${p.rank}위` : p.category_label}
          </a>
          {w.year ? (
            <>
              <i className="row__sep" aria-hidden="true">
                ·
              </i>
              <span>{w.year}</span>
            </>
          ) : null}
          {w.note ? (
            <>
              <i className="row__sep" aria-hidden="true">
                ·
              </i>
              <span className="row__note">{w.note}</span>
            </>
          ) : null}
          {watched ? (
            <span className="row__flag row__flag--watched" data-flag="watched">
              봤음
            </span>
          ) : null}
          {wished ? (
            <span className="row__flag row__flag--wish" data-flag="wish">
              찜
            </span>
          ) : null}
          {w.genrank_url ? (
            <>
              <i className="row__sep" aria-hidden="true">
                ·
              </i>
              <a
                className="row__src"
                href={w.genrank_url}
                target="_blank"
                rel="noopener noreferrer"
                data-genrank-link="work"
                title={`GenRank.com에서 「${w.title}」 원문 보기`}
              >
                GenRank 원문 ↗
              </a>
            </>
          ) : null}
        </p>
      </div>
      {wi.cls === 'free' ? (
        <HoverCard
          placement="above"
          alignment="start"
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
          <span className="row__avail" tabIndex={0}>
            {availInner}
          </span>
        </HoverCard>
      ) : (
        <span className="row__avail">{availInner}</span>
      )}
      <div className="row__act">
        {onToggleWatched ? (
          <button
            type="button"
            className={'rowtog' + (watched ? ' is-on' : '')}
            data-rowtog="watched"
            aria-pressed={watched}
            aria-label={`${w.title} 봤어요`}
            onClick={() => onToggleWatched(w.id)}
          >
            봤어요
          </button>
        ) : null}
        {onToggleWish ? (
          <button
            type="button"
            className={'rowtog rowtog--wish' + (wished ? ' is-on' : '')}
            data-rowtog="wish"
            aria-pressed={wished}
            aria-label={`${w.title} 찜`}
            onClick={() => onToggleWish(w.id)}
          >
            찜
          </button>
        ) : null}
        {wi.actKind === 'off' ? (
          <span className="watchbtn watchbtn--off" aria-label={`${w.title} — 지금은 볼 수 없어요`}>
            못 봄
          </span>
        ) : (
          <a
            className={'watchbtn' + (wi.actKind === 'free' ? ' watchbtn--free' : '')}
            href={wi.href}
            target="_blank"
            rel="noopener noreferrer"
            title={linkTitle}
            aria-label={`${w.title} — ${linkAria}`}
          >
            {wi.actLabel} <span aria-hidden="true">↗</span>
          </a>
        )}
      </div>
    </li>
  );
}

/* ── 상세 드로어 내용 (v6.3 — 3블록 즉시 스캔) ─────────────────
   ① 포스터 + 제목 + 장르/연도 + [바로보기 ↗]  ② AI 한 줄 판정  ③ 언급 막대 목록
   긴 방법론·출처·유의사항은 하단 작은 1줄(출처: GenRank · TMDB)로만 남긴다. */
function DrawerContent({w, ds, ix, st, onClose, sheet = false, watched = false, wished = false, onToggleWatched, onToggleWish, onRecOpen, fromPick = false, onRepick}) {
  const p = primaryApp(w);
  const cat = ix.catByKey[p.category];
  const i = info(w, st, ds, ix);
  const wi = watchInfo(w, st, ix);
  const mv = mentionVerdict(cat, w.title, ds);
  const gap = mentionGap(cat, w.title, ds);
  const mm = cat && cat.model_mentions;
  const row = mv ? mm.rows.find((r) => r.name === w.title) : null;

  let bv, vk;
  if (i.cls === 'on') {
    bv = 'success';
    vk = '지금 볼 수 있어요';
  } else if (i.cls === 'free') {
    bv = 'neutral';
    vk = '유튜브에서 무료';
  } else {
    bv = 'neutral';
    vk = i.veil;
  }

  const offers = w.offers.slice().sort((x, y) => (st.otts.indexOf(x.ott) >= 0 ? 0 : 1) - (st.otts.indexOf(y.ott) >= 0 ? 0 : 1));
  const allOttWhere = ottNames(ottOffers(w, ix.OTT), ix.OTT_NAME).join(' · ');
  const searchLink = isSearchUrl(wi.href);
  const linkTitle = searchLink ? `${wi.actName || wi.short} 검색 결과 페이지로 이동` : `${wi.actName || wi.short}에서 작품 페이지 열기`;
  /* v6.4 — 드로어 버튼은 실제로 열리는 플랫폼 이름을 그대로 쓴다: 넷플릭스 ↗ · 티빙 ↗
     v8 — 직통 재생 URL 이 없으면 「넷플릭스 검색 ↗」처럼 검색임을 이름에 붙인다 */
  const goBase = wi.actName || (wi.actKind === 'free' ? '유튜브' : '바로보기');
  const goLabel = isDirectUrl(wi.href) ? goBase : `${goBase} 검색`;
  /* v8 — 「못 봄」일 때 같은 분야(없으면 전체 상위작)에서 내 OTT로 볼 수 있는 대안 1~2편 */
  const rec = i.cls === 'off' ? altRecommendations(w, ds, ix, st) : null;
  const others = wi.actKind === 'off' ? offers : offers.filter((o) => o.url !== wi.href);

  let voteRows = [];
  if (mv && row) {
    const services = {};
    ds.meta.panel.forEach((x) => (services[x.key] = x));
    const max = Math.max(...row.counts);
    voteRows = mm.order
      .map((k, j) => ({k, c: row.counts[j]}))
      .sort((a, b) => b.c - a.c || mm.order.indexOf(a.k) - mm.order.indexOf(b.k))
      .map(({k, c}) => ({k, c, name: (services[k] && services[k].service) || k, w: max ? Math.round((100 * c) / max) : 0}));
  }

  const alsoLinks = others.map((o, oi) => {
    const nm = ix.OTT_NAME[o.ott] || o.ott;
    const free = o.kind === 'free' || o.kind === 'ads';
    const alsoSearch = isSearchUrl(o.url);
    return (
      <a
        key={o.ott + oi}
        className={'dw__also' + (free ? ' dw__also--free' : '')}
        href={o.url}
        target="_blank"
        rel="noopener noreferrer"
        title={alsoSearch ? `${nm} 검색 결과 페이지로 이동` : `${nm}에서 작품 페이지 열기`}
        aria-label={alsoSearch ? `${nm}에서 검색 열기 · 검색 결과 페이지로 이동` : `${nm}에서 열기`}
      >
        <OttMark k={o.ott} size={13} className="dw__alsomark" />
        {alsoSearch ? `${nm} 검색` : nm} <span aria-hidden="true">↗</span>
      </a>
    );
  });

  return (
    <div className="dw" data-dw={w.id}>
      <div className="dw__top">
        {!sheet ? (
          <button type="button" className="drawer__close" id="drawerClose" aria-label="닫기" onClick={onClose}>
            닫기
          </button>
        ) : null}
      </div>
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
            {p.category_label} {p.rank}위{w.year ? ` · ${w.year}` : ''}
          </p>
          <h2 id="drawerTitle" className="dw__title">
            {w.title}
          </h2>
          {w.genrank_url ? (
            <a
              className="dw__srclink"
              href={w.genrank_url}
              target="_blank"
              rel="noopener noreferrer"
              data-genrank-link="work"
              title={`GenRank.com에서 「${w.title}」 원문 보기`}
            >
              GenRank 원문 <span aria-hidden="true">↗</span>
            </a>
          ) : null}
          <div className={`dw__verdict dw__verdict--${i.cls}`} data-verdict="">
            <Badge variant={bv} label={vk} />
            {/* v7.2 — 데스크톱 드로어·모바일 바텀시트가 같은 제공처 목록을 보여 준다: 지금 볼 수 있으면 그 작품의 모든 국내 OTT 를 나열 */}
            <span className="dw__verdict-v" data-providers={allOttWhere}>
              {i.cls === 'on' ? allOttWhere : wi.where}
            </span>
          </div>
          {/* v8 — 봤어요 / 찜 1탭 로컬 체크 (로그인 없이 이 기기에만 저장) */}
          <div className="dw__marks" role="group" aria-label="봤어요와 찜">
            <button
              type="button"
              className={'dwmark' + (watched ? ' is-on' : '')}
              data-mark="watched"
              aria-pressed={watched}
              onClick={() => onToggleWatched && onToggleWatched(w.id)}
            >
              <svg viewBox="0 0 12 12" width="11" height="11" aria-hidden="true" focusable="false">
                <path d="M2.2 6.2l2.5 2.5 5-5.4" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              봤어요
            </button>
            <button
              type="button"
              className={'dwmark dwmark--wish' + (wished ? ' is-on' : '')}
              data-mark="wish"
              aria-pressed={wished}
              onClick={() => onToggleWish && onToggleWish(w.id)}
            >
              <svg viewBox="0 0 12 12" width="11" height="11" aria-hidden="true" focusable="false">
                <path d="M3 1.6h6a.8.8 0 0 1 .8.8v8.2L6 8.4 2.2 10.6V2.4a.8.8 0 0 1 .8-.8z" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" />
              </svg>
              찜
            </button>
            {fromPick ? (
              <button type="button" className="dwmark dwmark--pick" data-mark="pick" onClick={onRepick}>
                다시 뽑기
              </button>
            ) : null}
          </div>
        </div>
      </div>
      <div className="dw__body">
        {wi.actKind !== 'off' || others.length ? (
          <div className="dw__actions">
            {wi.actKind !== 'off' ? (
              <a
                className="btn btn--primary dw__go"
                href={wi.href}
                target="_blank"
                rel="noopener noreferrer"
                title={linkTitle}
                aria-label={`${w.title} — ${goLabel.replace(' 검색', '')}에서 보기${searchLink ? ' · 검색 결과 페이지로 이동' : ''}`}
              >
                {goLabel} <span aria-hidden="true">↗</span>
              </a>
            ) : null}
            {alsoLinks}
          </div>
        ) : null}

        {rec && rec.items.length ? (
          <div className="dw__rec" data-rec="1" data-rec-same={rec.same ? '1' : '0'}>
            <p className="dw__rec-k">
              <span className="dw__rec-dot" aria-hidden="true" />내 OTT에서 대신 볼 작품
            </p>
            <ul className="dw__reclist">
              {rec.items.map((x) => {
                const xp = primaryApp(x);
                const xw = watchInfo(x, st, ix);
                return (
                  <li key={x.id}>
                    <button
                      type="button"
                      className="dw__recbtn"
                      data-rec-work={x.id}
                      aria-label={`${x.title} — ${xw.where} · 이 작품 상세로 보기`}
                      onClick={() => onRecOpen && onRecOpen(x.id)}
                    >
                      <span className="dw__recthumb" aria-hidden="true">
                        {x.poster ? (
                          <img src={x.poster} alt="" width="44" height="66" loading="lazy" decoding="async" />
                        ) : (
                          <span className="dw__recthumbalt">{altKicker(x)}</span>
                        )}
                      </span>
                      <span className="dw__rectext">
                        <b>{x.title}</b>
                        <em>
                          <i className={`dw__recdot dw__recdot--${xw.cls}`} aria-hidden="true" />
                          {xw.where} · {xp.category_label} {xp.rank}위
                        </em>
                      </span>
                      <span className="dw__recgo">
                        보기 <span aria-hidden="true">→</span>
                      </span>
                    </button>
                  </li>
                );
              })}
            </ul>
            {!rec.same ? <p className="dw__recnote">같은 분야에 없어 전체 상위작에서 골랐어요</p> : null}
          </div>
        ) : null}

        {mv ? (
          <div className="dw__vote">
            <p
              className="dw__gap"
              data-gap={gap ? gap.spread : ''}
              data-gap-hi={gap ? gap.hiKey : ''}
              data-gap-lo={gap ? gap.loKey : ''}
              title={gap ? gap.text : undefined}
            >
              {mv.text}
            </p>
            <ul className="dw__vlist">
              {voteRows.map((r) => (
                <li key={r.k} className={'dw__vrow' + (r.c === 0 ? ' is-zero' : '') + (r.w === 100 && r.c > 0 ? ' is-top' : '')}>
                  <span className="dw__vname">{r.name}</span>
                  <span className="dw__vbar" aria-hidden="true">
                    <i style={{width: r.w + '%'}} />
                  </span>
                  <span className="dw__vnum">{r.c}</span>
                </li>
              ))}
            </ul>
          </div>
        ) : null}

        <p className="dw__foot-min">
          <span title="포스터·배경 이미지: TMDB — This product uses the TMDB API but is not endorsed or certified by TMDB.">
            출처: <a href={w.genrank_url} target="_blank" rel="noopener noreferrer">GenRank</a> · TMDB
          </span>
          <span className="dw__foot-note">플랫폼 직통 재생 URL 대신 공식 검색 화면을 열어요.</span>
          <a href={`w/${w.id}/index.html`}>작품 페이지 →</a>
        </p>
      </div>
    </div>
  );
}

/* ── 홈 앱 ───────────────────────────────────────────────── */
/* ── v11 시그니처 — 이달의 OTT 판정 영수증 (scripts/receipt.py receipt_html 과 같은 DOM·클래스) ── */
function Receipt({m, pricing, copied, onCopy, onExample}) {
  const checked = pricing.checked_at || m.checked_at || '';
  const basis = pricing.basis || m.basis || '';
  const footnote = pricing.footnote || m.footnote || '';
  const head = (
    <header className="rcpt__head">
      <p className="rcpt__kicker">
        <svg className="rcpt__ico" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">
          <path d="M3 1.5h10v13l-1.6-1.1-1.7 1.1-1.7-1.1L6.3 14.5 4.6 13.4 3 14.5z" fill="none" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round" />
          <path d="M5.5 5h5M5.5 7.5h5M5.5 10h3" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
        </svg>
        이달의 OTT 판정 영수증
      </p>
      <p className="rcpt__meta">
        GenRank.com {m.week_label} · AI 6곳 1위 {m.top1_total}편 기준 · {checked} 요금
      </p>
    </header>
  );
  const foot = (
    <footer className="rcpt__foot">
      <div className="rcpt__bars" aria-hidden="true" />
      <p className="rcpt__src">
        출처: GenRank.com · 요금 확인 <span className="nw">{checked}</span> · {basis}
      </p>
      {m.mode !== 'empty' ? (
        <button type="button" className={'rcpt__copy' + (copied ? ' is-copied' : '')} id="copyOttLink" data-receipt-copy onClick={onCopy}>
          {copied ? '복사했어요' : '이 판정 링크 복사'}
        </button>
      ) : null}
      <p className="rcpt__fine">{footnote}</p>
    </footer>
  );

  if (m.mode === 'empty') {
    return (
      <aside className="rcpt" id="receipt" data-receipt data-mode="empty" aria-label="이달의 OTT 판정 영수증">
        <div className="rcpt__paper">
          {head}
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
    <aside className="rcpt" id="receipt" data-receipt data-mode={m.mode} aria-label="이달의 OTT 판정 영수증">
      <div className="rcpt__paper">
        {head}
        <div className="rcpt__rule" aria-hidden="true" />
        {heroBlock}
        {stripBlock}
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
          {m.items.map((it) => (
            <li key={it.key} className={'rcpt__item' + (it.waste ? ' rcpt__item--waste' : '')} data-rcpt-item={it.key} data-waste={it.waste ? 1 : 0}>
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
              {it.waste ? (
                <span className="rcpt__stamp" data-rcpt-stamp aria-label="낭비 경고 — AI 추천 0편">
                  낭비 경고
                </span>
              ) : null}
            </li>
          ))}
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
        <p className="rcpt__rx" data-rcpt-rx aria-live="polite">
          <span className="rcpt__rxk">처방</span>
          <b>{m.prescription}</b>
        </p>
        <div className="rcpt__rule rcpt__rule--dash" aria-hidden="true" />
        {foot}
      </div>
    </aside>
  );
}

/* ── v12 — AI 반전 퀴즈 (1탭 뒤집기 · 3문항 탭 전환) ─────────────────────── */
function Quiz({items}) {
  const [idx, setIdx] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const q = items[idx] || items[0];
  const next = () => {
    setIdx((i) => (i + 1) % items.length);
    setRevealed(false);
  };
  const pick = (i) => {
    setIdx(i);
    setRevealed(false);
  };
  if (!q) return null;
  const pad = (n) => String(n).padStart(2, '0');
  return (
    <aside className="quiz" id="quiz" data-quiz data-revealed={revealed ? 'true' : 'false'} aria-label="AI 반전 퀴즈">
      <div className="quiz__top">
        <p className="quiz__kicker">
          <span className="quiz__spark" aria-hidden="true">!</span>
          AI 반전 퀴즈
          <span className="quiz__count tabular" data-quiz-count>{pad(idx + 1)} / {pad(items.length)}</span>
        </p>
        <div className="quiz__tabs" role="tablist" aria-label="반전 퀴즈 고르기">
          {items.map((it, i) => (
            <button
              key={it.key}
              type="button"
              role="tab"
              aria-selected={idx === i}
              className={'quiz__tab' + (idx === i ? ' is-on' : '')}
              data-quiz-tab={i}
              onClick={() => pick(i)}
            >
              {it.tab}
            </button>
          ))}
        </div>
      </div>
      <div className="quiz__body" id="quizPanel" role="tabpanel" data-quiz-panel={idx} data-quiz-key={q.key}>
        <p className="quiz__q" data-quiz-q>{q.question}</p>
        {!revealed ? (
          <div className="quiz__unrevealed" data-quiz-unrevealed>
            <button type="button" className="quiz__btn quiz__btn--reveal" data-quiz-reveal onClick={() => setRevealed(true)}>
              답 보기
            </button>
            <span className="quiz__hint">1탭이면 정답 공개</span>
          </div>
        ) : (
          <div className="quiz__answer" data-quiz-answer>
            <p className="quiz__a">
              <b data-quiz-aval>{q.answer}</b>
              <span className="quiz__asub" data-quiz-asub>{q.answer_sub}</span>
            </p>
            <p className="quiz__d" data-quiz-detail>{q.detail}</p>
            <div className="quiz__row">
              <a className="quiz__src" href={q.url} target="_blank" rel="noopener noreferrer" data-genrank-link="quiz" data-quiz-src>
                {q.src_label}
              </a>
              <button type="button" className="quiz__btn quiz__btn--next" data-quiz-next onClick={next}>
                다음 반전 →
              </button>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}

/* ── v12.1 — 「이번 주 한눈에」 요약 바: 1위 평균 나이 · 지난주 대비 변동 편수 · 요금 기준일 ──
   영수증이 길어질 때(예: 7곳 모두 선택) 왼쪽 퀴즈 아래가 비어 보이지 않도록,
   이번 주 전체에 대해 변하지 않는 핵심 수치 3개를 퀴즈 바로 아래에 둔다. (scripts/build_site.py week_summary_ssr 과 같은 DOM) */
function WeekSummary({s, checkedAt}) {
  if (!s) return null;
  return (
    <div className="wsum" id="weekSummary" data-week-summary role="group" aria-label="이번 주 데이터 요약">
      <p className="wsum__lead">
        <b>이번 주 한눈에</b>
        <span>GenRank.com {s.week}</span>
      </p>
      <div className="wsum__cell" data-wsum="age">
        <span className="wsum__cl">1위 {s.top1_n}편 평균 나이</span>
        <b className="wsum__cv tabular">{s.avg_age.toFixed(1)}년</b>
        <small className="wsum__cs">평균 {s.avg_year.toFixed(1)}년작</small>
      </div>
      <div className="wsum__cell" data-wsum="changed">
        <span className="wsum__cl">지난주 대비 순위 변동</span>
        <b className="wsum__cv tabular">{s.changed}편</b>
        <small className="wsum__cs">실제 작품 {s.tracked}편 중</small>
      </div>
      <div className="wsum__cell" data-wsum="checked">
        <span className="wsum__cl">요금 기준일</span>
        <b className="wsum__cv tabular">{checkedAt}</b>
        <small className="wsum__cs">7곳 최저 유료</small>
      </div>
    </div>
  );
}

/* ── v12 — 이번 주 AI 순위 급변 (WoW) 미니 보드 ───────────────────────────── */
function WowBoard({wow}) {
  if (!wow || (!wow.ups.length && !wow.downs.length)) return null;
  const row = (x, kind) => {
    const up = kind === 'up';
    return (
      <li
        key={`${kind}-${x.id}`}
        className={'wow__item wow__item--' + kind}
        data-wow={kind}
        data-work={x.id}
        data-prev={x.prev}
        data-rank={x.rank}
        data-delta={x.delta}
      >
        <a className="wow__link" href={`w/${x.id}/index.html`}>
          <span className="wow__pos tabular">
            <b>{x.rank}</b>
            <small>위</small>
          </span>
          <span className="wow__info">
            <b className="wow__name">「{x.title}」</b>
            <small className="wow__cat">{x.cat} · 지난주 {x.prev}위</small>
          </span>
          <span className={'wow__delta' + (up ? ' wow__delta--up' : ' wow__delta--down')}>
            <b>{up ? '▲' : '▼'} {Math.abs(x.delta)}</b>
            <small>계단</small>
          </span>
        </a>
      </li>
    );
  };
  return (
    <section className="wow" id="wow" aria-labelledby="wowTitle">
      <div className="wrap">
        <div className="wow__box">
          <div className="wow__head">
            <p className="wow__k">
              <span className="wow__dot" aria-hidden="true" />
              이번 주 AI 순위 급변 · WoW
            </p>
            <h2 className="wow__t" id="wowTitle">
              지난주보다 <b>{wow.changed}편</b>의 순위가 바뀌었어요
            </h2>
            <p className="wow__meta">
              GenRank.com {wow.week} · 지난주와 비교 가능한 실제 작품 {wow.tracked}편({wow.cats}개 분야 1~5위) 중 {wow.changed}편 변동
            </p>
            {wow.excluded.length || (wow.no_prev_cats || []).length ? (
              <p className="wow__note" data-wow-excluded>
                {wow.excluded.length ? `작품이 아니라 OTT 플랫폼명으로 잡힌 ${wow.excluded.length}건(${wow.excluded.join(', ')})은 제외` : ''}
                {wow.excluded.length && (wow.no_prev_cats || []).length ? ' · ' : ''}
                {(wow.no_prev_cats || []).length ? `${wow.no_prev_cats.join(', ')}는 지난주 순위 미제공` : ''}
              </p>
            ) : null}
          </div>
          <div className="wow__cols">
            <div className="wow__col">
              <p className="wow__colk">상승 TOP {wow.ups.length}</p>
              <ol className="wow__list">{wow.ups.map((x) => row(x, 'up'))}</ol>
            </div>
            <div className="wow__col">
              <p className="wow__colk">하락 TOP {wow.downs.length}</p>
              <ol className="wow__list">{wow.downs.map((x) => row(x, 'down'))}</ol>
            </div>
          </div>
          <div className="wow__foot">
            <p className="wow__refresh">
              <span className="wow__clock" aria-hidden="true">↻</span>
              {wow.refresh}
            </p>
            {wow.surge ? (
              <a className="wow__src" href={wow.surge.url} target="_blank" rel="noopener noreferrer" data-genrank-link="wow">
                {`GenRank 「${wow.surge.title}」 원문 ↗`}
              </a>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  );
}

export default function HomeApp({ds}) {
  const ix = useMemo(() => makeIndex(ds), [ds]);
  const viral = useMemo(() => computeViral(ds), [ds]);
  const isMobile = useIsMobile(640);
  const [st, setSt] = useState(() => loadState(ix.OTT));
  const [status, setStatus] = useState('all');
  const [group, setGroup] = useState('all');
  const [query, setQuery] = useState('');
  const [allOpen, setAllOpen] = useState(false);
  const [openId, setOpenId] = useState(null);
  const [copied, setCopied] = useState(false);
  /* v8 — 봤어요 / 찜 (localStorage) · 최근작(2020~) 토글 · 오늘 뭐 보지? 뽑기 · 토스트 */
  const [watched, setWatched] = useState(() => loadIds(WATCHED_KEY_STORE));
  const [wish, setWish] = useState(() => loadIds(WISH_KEY_STORE));
  const [recentOnly, setRecentOnly] = useState(false);
  const [pickId, setPickId] = useState(null);
  const [toastMsg, setToastMsg] = useState('');
  const toastTimer = useRef(null);
  /* v7.2.1 — 모바일(≤767px): 1줄 컴팩트 필터 바 + 접히는 패널(ott·빠른 필터) + 슬라이드 검색 */
  const [mOpen, setMOpen] = useState(false);
  const [mSearch, setMSearch] = useState(false);
  /* v9 — 구체적인 순간 스위치 · ErrorBoundary 검증용 테스트 훅 */
  const [moment, setMoment] = useState('pay');
  const [boom, setBoom] = useState(false);
  const mfilterRef = useRef(null);
  const copiedTimer = useRef(null);
  const lastWork = useRef(null);

  const top1 = ix.top1;
  const workById = ix.workById;

  /* v7.2 — 선택 조합을 localStorage 와 URL 쿼리(?ott=…)에 같이 저장한다. */
  useEffect(() => {
    try {
      localStorage.setItem(OTT_KEY_STORE, JSON.stringify(st.none ? ['none'] : st.otts));
    } catch (e) {
      /* ignore */
    }
    syncUrl(st);
  }, [st]);

  useEffect(() => () => {
    clearTimeout(copiedTimer.current);
    clearTimeout(toastTimer.current);
  }, []);

  /* v9 — ErrorBoundary 검증 훅: window 이벤트로만 발생 (사용자 동작 아님) */
  useEffect(() => {
    const h = () => setBoom(true);
    window.addEventListener('gr:boom', h);
    return () => window.removeEventListener('gr:boom', h);
  }, []);

  /* v8 — 봤어요 / 찜을 이 기기의 localStorage 에 바로 저장한다 (로그인 0) */
  useEffect(() => {
    saveIds(WATCHED_KEY_STORE, watched);
  }, [watched]);
  useEffect(() => {
    saveIds(WISH_KEY_STORE, wish);
  }, [wish]);
  const watchedSet = useMemo(() => new Set(watched), [watched]);
  const wishSet = useMemo(() => new Set(wish), [wish]);
  const toggleWatched = useCallback((id) => {
    setWatched((prev) => (prev.indexOf(id) >= 0 ? prev.filter((x) => x !== id) : [...prev, id]));
  }, []);
  const toggleWish = useCallback((id) => {
    setWish((prev) => (prev.indexOf(id) >= 0 ? prev.filter((x) => x !== id) : [...prev, id]));
  }, []);
  const showToast = useCallback((msg) => {
    setToastMsg(msg);
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToastMsg(''), 2800);
  }, []);

  /* v7.1 — 키보드: 「/」 를 누르면 검색창으로, 검색 중 Esc 를 누르면 검색어를 지운다 */
  useEffect(() => {
    const onKey = (e) => {
      if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || openId) return;
      const t = e.target;
      const tag = t && t.tagName ? t.tagName : '';
      const typing = tag === 'INPUT' || tag === 'TEXTAREA' || !!(t && t.isContentEditable);
      if (e.key === '/' && !typing) {
        const inp = document.querySelector('#searchBox input');
        if (inp) {
          e.preventDefault();
          inp.focus();
          if (inp.select) inp.select();
        }
      } else if (e.key === 'Escape') {
        if (typing && query) setQuery('');
        else if (mOpen) setMOpen(false);
        else if (mSearch) setMSearch(false);
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [openId, query, mOpen, mSearch]);

  /* v7.2.1 — 검색어가 있으면 모바일 검색줄을 자동으로 열어 둔다(배지 표시) */
  useEffect(() => {
    if (query.trim()) setMSearch(true);
  }, [query]);

  /* v7.2.1 — 모바일 🔍 토글: 열 때 입력창 포커스, 닫을 때 검색어도 정리한다 */
  const focusSearchInput = () => {
    setTimeout(() => {
      const inp = document.querySelector('#searchBox input');
      if (inp && inp.focus) inp.focus();
    }, 80);
  };
  const toggleMSearch = useCallback(() => {
    setMSearch((prev) => {
      if (prev) {
        setQuery('');
        return false;
      }
      focusSearchInput();
      return true;
    });
  }, []);
  const closeMFilter = useCallback(() => {
    setMOpen(false);
    if (!query.trim()) setMSearch(false);
  }, [query]);

  /* v6.3 — 좌측 라벨은 짧게: 「2026 53주차 · 12.27」 */
  const weekCompact = useMemo(() => {
    const m = String(ds.meta.week_label || '').match(/(\d{4})-(\d+)주/);
    const e = String(ds.meta.edition_date || '').match(/(\d+)월\s*(\d+)일/);
    const a = m ? `${m[1]} ${m[2]}주차` : ds.meta.week_label;
    const b = e ? `${e[1]}.${e[2]}` : '';
    return b ? `${a} · ${b}` : a;
  }, [ds]);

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

  /* v6.3 — 첫 화면 데이터 훅: 1위 9편의 OTT별 편수 · 평균 연식 (dataset.json 에서만 계산) */
  const heroStats = useMemo(() => top1Stats(ds, ix), [ds, ix]);
  /* v7 — 「왜 1위가 다 고전일까?」 실측 한 줄 */
  const classicLine = useMemo(() => classicReason(ds), [ds]);
  const avgAgeLabel = heroStats.years ? `평균 ${heroStats.avgAge.toFixed(1).replace(/\.0$/, '')}년 된 작품` : '';
  const perOttLine = useMemo(
    () =>
      ix.OTT.slice()
        .sort((a, b) => heroStats.byOtt[b] - heroStats.byOtt[a] || ix.OTT.indexOf(a) - ix.OTT.indexOf(b))
        .map((k) => `${ix.OTT_NAME[k]} ${heroStats.byOtt[k]}/${heroStats.total}`)
        .join(' · '),
    [heroStats, ix]
  );

  const q = query.trim().toLowerCase();
  const searching = q.length > 0;
  const catIdx = useCallback((w) => ix.CAT_ORDER.indexOf(primaryApp(w).category), [ix]);

  const statusOk = useCallback(
    (w) => {
      const s = stateOf(w, st, ix.OTT);
      if (status === 'all') return true;
      if (status === 'watch') return s === 'on';
      if (status === 'free') return s === 'free';
      if (status === 'miss') return s === 'off';
      if (status === 'unwatched') return !watchedSet.has(w.id);
      if (status === 'wish') return wishSet.has(w.id);
      return true;
    },
    [st, status, ix, watchedSet, wishSet]
  );

  /* v6.1 — 검색어가 있으면 44편 전체에서 먼저 검색 결과 집합을 만들고,
     빠른 필터 카운트는 그 검색 결과(＋최근작 토글) 안에서 센다.
     v8 — 안 본 것 · 찜 개수도 같은 기준으로 실시간 연동. */
  const searchBase = useMemo(
    () => (searching ? ds.works.filter((w) => matchesQuery(w, q, ix)) : []),
    [searching, ds, q, ix]
  );
  const pool = searching ? searchBase : top1;
  const recentPool = useMemo(() => (recentOnly ? pool.filter(isRecentWork) : pool), [pool, recentOnly]);
  const pillCounts = useMemo(() => {
    const c = stateCounts(recentPool, st, ix);
    c.unwatched = recentPool.filter((w) => !watchedSet.has(w.id)).length;
    c.wish = recentPool.filter((w) => wishSet.has(w.id)).length;
    return c;
  }, [recentPool, st, ix, watchedSet, wishSet]);

  /* 9편 목록 — 검색어가 있으면 44편 전체의 검색 결과 안에서 빠른 필터를 적용한다 */
  const listRows = useMemo(() => {
    if (searching) {
      return recentPool
        .filter((w) => statusOk(w))
        .sort((a, b) => primaryApp(a).rank - primaryApp(b).rank || catIdx(a) - catIdx(b));
    }
    return recentPool.filter((w) => statusOk(w));
  }, [searching, recentPool, statusOk, catIdx]);

  const baseScope = status === 'all' ? '이번 주 1위' : status === 'watch' ? '볼 수 있는 1위' : status === 'free' ? '무료로 볼 수 있는 1위' : status === 'miss' ? '볼 수 없는 1위' : status === 'unwatched' ? '안 본 1위' : '찜한 1위';
  const listScope = searching ? '검색 결과' : recentOnly ? (status === 'all' ? '최근작(2020~) 1위' : `최근작 ${baseScope}`) : baseScope;

  /* 44편 전체 목록 */
  const allBase = useMemo(
    () => ds.works.filter((w) => (group === 'all' || primaryApp(w).group === group) && matchesQuery(w, q, ix)),
    [ds, group, q, ix]
  );
  const allPool = useMemo(() => (recentOnly ? allBase.filter(isRecentWork) : allBase), [allBase, recentOnly]);
  const allRows = useMemo(
    () => allPool.filter((w) => statusOk(w)).sort((a, b) => primaryApp(a).rank - primaryApp(b).rank || catIdx(a) - catIdx(b)),
    [allPool, statusOk, catIdx]
  );

  /* ── 칩 값 ── */
  const chipValues = st.none ? ['none'] : st.otts.length ? st.otts : ['all'];
  /* v7.2 — 개별 OTT 는 켜고 끄기 토글(복수 선택), 「전체」·「구독 없음」은 전용 동작으로 되돌린다.
     모두 꺼지면 자동으로 「전체」로 복귀. */
  const onChips = useCallback(
    (vals) => {
      const arr = (Array.isArray(vals) ? vals : [vals]).filter(Boolean);
      const rest = arr.filter((k) => k !== 'all' && k !== 'none');
      const prevAll = !st.none && st.otts.length === 0;
      const prevNone = st.none;
      const wantAll = arr.indexOf('all') >= 0;
      const wantNone = arr.indexOf('none') >= 0;
      if (wantAll && !prevAll) {
        setSt({otts: [], none: false});
        return;
      }
      if (wantNone && !prevNone) {
        setSt({otts: [], none: true});
        return;
      }
      if (rest.length) {
        setSt({otts: rest, none: false});
        return;
      }
      if (wantNone && !prevAll) {
        setSt({otts: [], none: true});
        return;
      }
      setSt({otts: [], none: false});
    },
    [st]
  );

  const addOtt = useCallback((k) => {
    setSt((prev) => {
      const otts = prev.none ? [k] : prev.otts.indexOf(k) >= 0 ? prev.otts : [...prev.otts, k];
      return {otts, none: false};
    });
  }, []);
  const removeOtt = useCallback((k) => {
    setSt((prev) => ({otts: prev.otts.filter((x) => x !== k), none: false}));
  }, []);

  /* ── 화면 읽어 주기 ── */
  useEffect(() => {
    const el = document.getElementById('srStatus');
    if (!el) return;
    const n = countsTop1;
    const tail = ` 목록에 ${listRows.length}편 보임.`;
    let msg;
    if (st.none) msg = `구독 없음으로 선택했어요. 유튜브에서 무료로 볼 수 있는 1위 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else if (!st.otts.length) msg = `OTT 선택을 비웠어요. 국내 OTT 전체 기준으로 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else msg = `${st.otts.map((k) => ix.OTT_NAME[k]).join(' + ')} 선택. 1위 ${top1.length}편 가운데 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    el.textContent = msg;
  }, [st, countsTop1, listRows.length, top1.length, ix]);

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

  /* v6.4 — 9칸 세그먼트 게이지: 1위 9편을 순서대로 한 칸씩. 볼 수 있음 / 유튜브 무료 / 못 봄 */
  const gauge = useMemo(
    () =>
      top1.map((w, i) => {
        const c = stateOf(w, st, ix.OTT);
        return {id: w.id, rank: i + 1, title: w.title, state: c === 'on' ? 'on' : c === 'free' ? 'free' : 'off'};
      }),
    [top1, st, ix]
  );
  const gaugeLabel = `1위 ${top1.length}편 중 볼 수 있음 ${countsTop1.watch}편, 유튜브 무료 ${countsTop1.free}편, 못 봄 ${countsTop1.miss}편`;

  /* ── v6.4 판정: 큰 숫자 1개 + 9칸 게이지 + 자연어 요약 1줄 + 핵심 훅 1줄 ── */
  const verdict = useMemo(() => {
    const n = countsTop1;
    const total = top1.length;
    const big = st.none ? n.free : n.watch;
    const scopeLabel = st.none
      ? '구독 없음'
      : st.otts.length
      ? st.otts.map((k) => ix.OTT_NAME[k]).join(' + ') + ' 기준'
      : '전체 OTT';
    const unit = st.none ? '편 무료로 볼 수 있어요' : '편 볼 수 있어요';
    const selNames = st.otts.map((k) => ix.OTT_NAME[k]).join(' + ');
    /* v6.4 — 「유료 8 · 무료 1 · 못 봄 0」 → 「볼 수 있음 8 · 무료 1 · 못 봄 0」, OTT 선택 시 「디즈니+로 0편 · 무료 1 · 못 봄 8」 */
    const summary = st.none
      ? `무료 ${n.free}편 · 못 봄 ${n.miss}`
      : st.otts.length
      ? `${selNames}${roParticle(selNames)} ${n.watch}편 · 무료 ${n.free} · 못 봄 ${n.miss}`
      : `볼 수 있음 ${n.watch} · 무료 ${n.free} · 못 봄 ${n.miss}`;
    /* v6.4 — 핵심 훅 1줄을 사람 말로. 연식은 보조 배지로 분리해 한 문장에 두 사실을 섞지 않는다. */
    let dynamic = '';
    if (st.none) {
      const best = marginal.cands[0];
      dynamic = best && best.gained.length ? `${best.name}${objParticle(best.name)} 고르면 ${best.gained.length}편을 더 볼 수 있어요` : `구독 없이 볼 수 있는 1위는 ${n.free}편이에요`;
    } else if (!st.otts.length) {
      const zero = ix.OTT.filter((k) => heroStats.byOtt[k] === 0)[0];
      dynamic = zero ? `구독 하나면 빈칸이 생겨요 (${ix.OTT_NAME[zero]} 0/${total})` : `OTT를 고르면 볼 수 있는 편수를 세어 드려요`;
    } else if (n.miss === 0) {
      dynamic = `${selNames}${roParticle(selNames)} 모두 볼 수 있어요`;
    } else {
      const best = marginal.cands[0];
      dynamic = best && best.gained.length ? `${best.name}${objParticle(best.name)} 더하면 ${best.gained.length}편을 더 볼 수 있어요` : `${selNames}${roParticle(selNames)} ${n.watch}편 볼 수 있어요`;
    }
    return {big, total, scopeLabel, unit, summary, hint: dynamic};
  }, [countsTop1, st, top1, marginal, ix, heroStats]);

  /* v11 — 구독 영수증·손해 계산기: 선택 조합이 바뀌면 즉시 다시 계산 */
  const rcpt = useMemo(() => computeReceipt(ds, PRICING, st), [ds, st]);
  const applyExample = useCallback(() => setSt({otts: ['tving', 'disneyplus'], none: false}), []);

  const dockHint = st.none
    ? '구독 없음 선택 중'
    : st.otts.length
    ? st.otts.map((k) => ix.OTT_NAME[k]).join(' + ') + ' 선택 중'
    : '내 OTT 선택';

  /* v7.2.1 — 모바일 컴팩트 바 1줄 요약: 「내 OTT · 전체」 / 「넷플릭스 + 티빙」 / 「구독 없음」 + 활성 빠른 필터 「· 못 봄」 */
  const mSummary = useMemo(() => {
    let base;
    if (st.none) base = '구독 없음';
    else if (st.otts.length) {
      const names = st.otts.map((k) => ix.OTT_NAME[k]);
      base = names.length <= 2 ? names.join(' + ') : `${names[0]} + ${names[1]} 외 ${names.length - 2}곳`;
    } else base = '내 OTT · 전체';
    const stShort = status === 'watch' ? '볼 수 있음' : status === 'free' ? '무료' : status === 'miss' ? '못 봄' : status === 'unwatched' ? '안 본 것' : status === 'wish' ? '찜' : '';
    const parts = [base];
    if (stShort) parts.push(stShort);
    if (recentOnly) parts.push('최근작');
    return parts.join(' · ');
  }, [st, status, ix, recentOnly]);

  /* v7.2.1 — 모바일 패널 「초기화」: OTT 선택·빠른 필터·검색어를 모두 처음 상태로 */
  const resetAllFilters = () => {
    setSt({otts: [], none: false});
    setStatus('all');
    setQuery('');
    setRecentOnly(false);
  };

  /* v7.2 — 선택 조합이 「전체」가 아닐 때만 보이는 「링크 복사」: 현재 조합 URL 을 클립보드로 */
  const hasSel = st.none || st.otts.length > 0;
  const copyLink = useCallback(() => {
    const q = ottQuery(st);
    const url = window.location.origin + window.location.pathname + (q ? `?ott=${q}` : '');
    copyPlain(url, () => {
      setCopied(true);
      clearTimeout(copiedTimer.current);
      copiedTimer.current = setTimeout(() => setCopied(false), 1500);
    });
  }, [st]);

  /* v7.2 — 전체 44편 우측 카운트: 선택 OTT·분야 필터·최근작까지 반영한 실시간 수치 */
  const allBaseCounts = useMemo(() => stateCounts(allPool, st, ix), [allPool, st, ix]);
  const allCountText = !hasSel
    ? `${allPool.length}편`
    : st.none
    ? `${allPool.length}편 중 ${allBaseCounts.free}편 무료`
    : `${allPool.length}편 중 ${allBaseCounts.watch}편 볼 수 있음`;

  /* v8 — 「오늘 뭐 보지?」: 지금 조건으로 볼 수 있거나 무료인 작품 중 안 본 작품 하나를 뽑아 드로어로 연다.
     모두 봤으면 짧은 안내 뒤 전체(볼 수 있는 작품)에서 뽑는다. */
  const pickToday = useCallback(() => {
    const eligible = ds.works.filter((w) => {
      const s = stateOf(w, st, ix.OTT);
      return s === 'on' || s === 'free';
    });
    if (!eligible.length) {
      showToast('지금 조건에서 볼 수 있는 작품이 없어요');
      return;
    }
    const unseen = eligible.filter((w) => !watchedSet.has(w.id));
    let cand = unseen;
    if (!unseen.length) {
      showToast('안 본 작품을 다 보셨네요! 전체에서 뽑았어요');
      cand = eligible;
    }
    if (cand.length > 1 && openId) {
      const next = cand.filter((w) => w.id !== openId);
      if (next.length) cand = next;
    }
    const pick = cand[Math.floor(Math.random() * cand.length)];
    setPickId(pick.id);
    setOpenId(pick.id);
  }, [ds, st, ix, watchedSet, openId, showToast]);

  /* ── 드로어 ── */
  const openWork = openId ? workById[openId] : null;
  if (openWork) lastWork.current = openWork;
  const shownWork = openWork || lastWork.current;
  const fromPick = !!openId && pickId === openId;
  const closeWork = () => {
    setOpenId(null);
    setPickId(null);
  };
  const switchWork = (id) => {
    setPickId(null);
    setOpenId(id);
  };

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
    setQuery('');
    setRecentOnly(false);
  };

  /* ── 목록 빈 상태 ── */
  const emptyInfo = useMemo(() => {
    if (listRows.length) return null;
    const names = st.otts.map((k) => ix.OTT_NAME[k]);
    let title, txt;
    if (searching) {
      title = `「${query.trim()}」에 맞는 작품이 없어요`;
      txt = '제목이나 장르를 다르게 입력하거나 검색어를 지워 보세요.';
    } else if (status === 'unwatched') {
      title = recentOnly ? '최근작 1위를 모두 보셨어요' : '1위 작품을 모두 보셨어요';
      txt = '전체 44편에서 안 본 작품을 찾아보세요.';
    } else if (status === 'wish') {
      title = '찜한 작품이 없어요';
      txt = '작품을 열어 「찜」을 누르면 여기에 모여요.';
    } else if (recentOnly && status === 'all') {
      title = '2020년 이후 1위 작품이 없어요';
      txt = '「최근작(2020~)」을 끄고 전체 1위를 확인해 보세요.';
    } else if (st.none && status === 'watch') {
      title = '구독 없이 볼 수 있는 1위가 없어요';
      txt = '유튜브 무료를 눌러 무료로 볼 수 있는 작품을 확인해 보세요.';
    } else if (names.length && status === 'watch') {
      title = names.join(' + ') + '에서는 볼 수 있는 1위가 없어요';
      txt = 'OTT를 바꾸거나 조건을 전체로 돌려 보세요.';
    } else if (names.length && status === 'miss') {
      title = names.join(' + ') + '에서 못 보는 1위가 없어요';
      txt = '고른 OTT만으로 1위를 모두 볼 수 있어요.';
    } else {
      title = '이 조건에 맞는 작품이 없어요';
      txt = '조건을 “전체”로 돌려 보세요.';
    }
    return {title, txt};
  }, [listRows.length, st, status, q, query, ix, searching, recentOnly]);

  /* ── 44편 전체 커버리지 ── */
  const cover = useMemo(() => minCover(top1, ix.OTT), [top1, ix]);
  const coverNames = cover.map((k) => ix.OTT_NAME[k]).join(' · ');
  const ytFree = top1.filter((w) => w.yt_free);
  const noOtt = top1.filter((w) => !(w.ott_keys || []).length && !w.yt_free);
  const ottTop1 = top1.length - ytFree.length - noOtt.length;

  const listRanks = useMemo(() => {
    const m = {};
    top1.forEach((w, i) => (m[w.id] = i + 1));
    return m;
  }, [top1]);

  if (boom) throw new Error('gr:boom test');

  return (
    <>
      <section className="dash" id="top" aria-labelledby="h1">
        <div className="wrap dash__in dash__in--v12">
          <div className="dash__col">
          <div className="dash__mast">
            <p className="dash__eyebrow">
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
            <h1 className="dash__h1" id="h1">
              AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?
            </h1>
            <p className="dash__sub" id="heroMoment">
              {(MOMENTS.find((m) => m.key === moment) || MOMENTS[0]).text}
            </p>
          </div>
          {/* v11 — 히어로 7개 OTT 1탭 토글 칩: 누르는 즉시 오른쪽 영수증이 다시 계산된다 */}
          <div className="hero__ott" role="group" aria-label="내 OTT 선택 — 누르면 영수증이 바로 계산돼요">
            <p className="hero__otth">
              {!st.otts.length && !st.none ? <span className="ott__hintdot" aria-hidden="true" /> : null}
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
          <Quiz items={viral.quiz} />
          <WeekSummary s={viral.week_summary} checkedAt={PRICING.checked_at} />
          </div>
          <Receipt m={rcpt} pricing={PRICING} copied={copied} onCopy={copyLink} onExample={applyExample} />
        </div>
      </section>

      <section className="board" id="list" aria-labelledby="listScope">
        <div className="wrap">
          <div className={'mfilter' + (mOpen ? ' is-open' : '') + (mSearch ? ' is-search' : '')} id="mFilter" ref={mfilterRef}>
            {/* v7.2.1 — 모바일 전용 1줄 컴팩트 바(48px): OTT·빠른 필터 요약 + 🔍 검색 토글. 데스크톱에서는 display:none */}
            <div className="mbar" role="group" aria-label="OTT·빠른 필터와 검색">
              <button
                type="button"
                className="mbar__t"
                id="mFilterToggle"
                aria-expanded={mOpen}
                aria-controls="mFilterPanel"
                aria-label={`OTT·빠른 필터 ${mOpen ? '접기' : '펼치기'} — ${mSummary}`}
                onClick={() => setMOpen((o) => !o)}
              >
                {!hasSel && status === 'all' ? <span className="mbar__dot" aria-hidden="true" /> : null}
                <span className="mbar__label" id="mFilterLabel">{mSummary}</span>
                <svg className="mbar__chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                  <path d="M4 6l4 4 4-4" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>
              <span className="mbar__sep" aria-hidden="true" />
              <button
                type="button"
                className="mbar__s"
                id="mSearchToggle"
                aria-expanded={mSearch}
                aria-controls="searchBox"
                aria-label={searching ? `검색 중: ${query.trim()} — 검색 닫기` : mSearch ? '검색 닫기' : '검색 열기'}
                onClick={toggleMSearch}
              >
                <svg width="19" height="19" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                  <circle cx="9" cy="9" r="5.5" stroke="currentColor" strokeWidth="1.7" />
                  <path d="M13.2 13.2L17 17" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" />
                </svg>
                {searching ? <i className="mbar__badge" aria-hidden="true" /> : null}
              </button>
            </div>
            {mOpen ? (
              <div className="mfilter__scrim" aria-hidden="true" onClick={closeMFilter} />
            ) : null}
            <div className="mpanel" id="mFilterPanel">
              <div className="mpanel__in">
                <div className="bar">
                  <div id="quickFilter">
                    <SegmentedControl label="빠른 필터" value={status} onChange={setStatus} size="sm">
                      <SegmentedControlItem value="all" label={`전체 (${pillCounts.total})`} />
                      <SegmentedControlItem value="watch" label={`볼 수 있음 (${pillCounts.watch})`} />
                      <SegmentedControlItem value="free" label={`무료 (${pillCounts.free})`} />
                      <SegmentedControlItem value="miss" label={`못 봄 (${pillCounts.miss})`} />
                      <SegmentedControlItem value="unwatched" label={`안 본 것 (${pillCounts.unwatched})`} />
                      <SegmentedControlItem value="wish" label={`찜 (${pillCounts.wish})`} />
                    </SegmentedControl>
                    <ToggleButton
                      className="qftoggle"
                      label="최근작(2020~)"
                      tooltip="2020년 이후 작품만 보기"
                      isPressed={recentOnly}
                      onPressedChange={setRecentOnly}
                      size="sm"
                    >
                      최근작(2020~)
                    </ToggleButton>
                  </div>
                  <div className="bar__search" id="searchBox">
                    <TextInput label="제목 또는 장르로 찾기" isLabelHidden type="search" placeholder="제목 또는 장르 검색…" value={query} onChange={setQuery} />
                    <kbd className="searchkbd" aria-hidden="true">/</kbd>
                  </div>
                </div>

                {/* 모바일 패널 하단(데스크톱 숨김): 초기화 · 완료 */}
                <div className="mpanel__foot">
                  <button type="button" className="mfootbtn" id="mReset" onClick={resetAllFilters}>초기화</button>
                  <button type="button" className="mfootbtn mfootbtn--done" id="mDone" onClick={closeMFilter}>완료</button>
                </div>
              </div>
            </div>
          </div>

          <div className="rowshead">
            <h2 className="rowshead__t">
              <span id="listScope">{listScope}</span> <span className="rowshead__n" id="listCount">{listRows.length}편</span>
            </h2>
            <div className="rowshead__side">
              {searching ? (
                <button type="button" className="linkbtn" onClick={() => setQuery('')}>
                  검색 지우기 ×
                </button>
              ) : null}
              <button
                type="button"
                className="todaybtn"
                id="todayPick"
                onClick={pickToday}
                aria-label="오늘 뭐 보지? 내 OTT에서 볼 수 있는 안 본 작품 하나 뽑기"
              >
                <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true" focusable="false">
                  <path d="M2 4.5h8.2M7.6 2l2.5 2.5-2.5 2.5M14 11.5H5.8M8.4 9l-2.5 2.5L8.4 14" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
                오늘 뭐 보지?
              </button>
            </div>
          </div>
          {searching ? (
            <ol className="rows" id="topGrid" aria-label="검색 결과">
              {listRows.map((w, idx) => (
                <Row
                  key={w.id}
                  w={w}
                  rank={idx + 1}
                  showCatRank
                  st={st}
                  ix={ix}
                  onOpen={setOpenId}
                  eager={idx === 0}
                  watched={watchedSet.has(w.id)}
                  wished={wishSet.has(w.id)}
                  onToggleWatched={toggleWatched}
                  onToggleWish={toggleWish}
                />
              ))}
            </ol>
          ) : (
            <ul className="cards" id="topGrid" aria-label="이번 주 1위 작품 목록">
              {listRows.map((w) => {
                const rk = listRanks[w.id] || 1;
                return (
                  <PosterCard
                    key={w.id}
                    w={w}
                    rank={rk}
                    st={st}
                    ix={ix}
                    onOpen={setOpenId}
                    eager={rk === 1}
                    watched={watchedSet.has(w.id)}
                    wished={wishSet.has(w.id)}
                  />
                );
              })}
            </ul>
          )}
          <div id="emptySlot">
            {emptyInfo ? (
              <div className="empty" id="empty">
                <p className="empty__title">{emptyInfo.title}</p>
                <p className="empty__txt">{emptyInfo.txt}</p>
                <div className="empty__actions">
                  <Button variant="secondary" size="sm" label="필터 초기화" onClick={resetFilters}>
                    필터 초기화
                  </Button>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      </section>

      <WowBoard wow={viral.wow} />

      <section className="sec sec--rule allworks" id="allworks" aria-labelledby="allTitle">
        <div className="wrap">
          <div className="allhead">
            <div>
              <p className="eyebrow">
                <span className="eyebrow__no">01</span>전체 목록
              </p>
              <h2 className="sec__title" id="allTitle">
                9개 분야 1~5위, {ds.works.length}편
              </h2>
              <p className="sec__lede">위 9편 말고 {ds.works.length - top1.length}편이 더 있어요. 펼치면 분야별로 찾아 바로 볼 수 있어요.</p>
            </div>
            <Button id="allToggle" variant="secondary" size="md" label={allOpen ? '전체 44편 접기' : '전체 44편 보기'} aria-expanded={allOpen} aria-controls="allPanel" onClick={() => setAllOpen((o) => !o)}>
              {allOpen ? `전체 ${ds.works.length}편 접기 ↑` : `전체 ${ds.works.length}편 보기 ↓`}
            </Button>
          </div>
          {allOpen ? (
            <div id="allPanel">
              <div className="allboard">
                <div className="allbar">
                  <span className="allbar__k">분야</span>
                  <div id="allGroups">
                    <SegmentedControl label="분야" value={group} onChange={setGroup} size="sm">
                      <SegmentedControlItem value="all" label={`전체 ${ds.works.length}`} />
                      {ds.groups.map((g) => (
                        <SegmentedControlItem key={g.key} value={g.key} label={g.label} />
                      ))}
                    </SegmentedControl>
                  </div>
                  <span className="allbar__count tabular" id="allCount">
                    {allCountText}
                  </span>
                </div>
                <ol className="rows rows--all" id="allGrid" aria-label={`전체 ${ds.works.length}편 목록`}>
                  {allRows.map((w, idx) => (
                    <Row
                      key={w.id}
                      w={w}
                      rank={idx + 1}
                      showCatRank
                      st={st}
                      ix={ix}
                      onOpen={setOpenId}
                      watched={watchedSet.has(w.id)}
                      wished={wishSet.has(w.id)}
                      onToggleWatched={toggleWatched}
                      onToggleWish={toggleWish}
                    />
                  ))}
                </ol>
                {allRows.length === 0 ? (
                  <div className="empty empty--all" id="allEmpty">
                    <p className="empty__title">이 분야·조건에 맞는 작품이 없어요</p>
                    <p className="empty__txt">분야를 “전체”로 돌리거나 검색어를 지워 보세요.</p>
                    <div className="empty__actions">
                      <Button
                        variant="secondary"
                        size="sm"
                        label="필터 초기화"
                        onClick={() => {
                          resetFilters();
                          setGroup('all');
                        }}
                      >
                        필터 초기화
                      </Button>
                    </div>
                  </div>
                ) : null}
              </div>
            </div>
          ) : null}
        </div>
      </section>

      <section className="sec sec--rule addone" id="addone" aria-labelledby="addOneTitle">
        <div className="wrap">
          <p className="eyebrow">
            <span className="eyebrow__no">02</span>하나만 더 고른다면?
          </p>
          <h2 className="sec__title" id="addOneTitle">
            OTT 하나만 더하면, 몇 편이 더 열릴까요?
          </h2>
          <div id="addOneApp">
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
            </div>
          </div>
          <p className="marginal__cover">
            <b>전부 보려면 최소 {cover.length}곳</b> — OTT에 있는 1위 {ottTop1}편을 모두 보려면 {coverNames}.{' '}
            {noOtt.length ? `나머지 ${noOtt.length}편은 국내 OTT에서는 볼 수 없어요.` : ytFree.length ? `나머지 ${ytFree.length}편(${ytFree.map((w) => `「${w.title}」`).join(' · ')})은 유튜브에서 무료로 볼 수 있어요.` : ''}
          </p>
        </div>
      </section>

      {typeof document !== 'undefined'
        ? createPortal(
            <>
              {isMobile ? (
                <BottomSheet
          isOpen={!!openWork}
          onOpenChange={(o) => {
            if (!o) closeWork();
          }}
          label={shownWork ? `${shownWork.title} 상세` : '작품 상세'}
          height="tall"
          padding={0}
        >
          {shownWork ? (
            <DrawerContent
              key={shownWork.id}
              w={shownWork}
              ds={ds}
              ix={ix}
              st={st}
              onClose={closeWork}
              sheet
              watched={watchedSet.has(shownWork.id)}
              wished={wishSet.has(shownWork.id)}
              onToggleWatched={toggleWatched}
              onToggleWish={toggleWish}
              onRecOpen={switchWork}
              fromPick={fromPick}
              onRepick={pickToday}
            />
          ) : null}
        </BottomSheet>
      ) : (
        <Drawer
          isOpen={!!openWork}
          onOpenChange={(o) => {
            if (!o) closeWork();
          }}
          label={shownWork ? `${shownWork.title} 상세` : '작품 상세'}
          width={520}
          padding={0}
        >
          {shownWork ? (
            <DrawerContent
              key={shownWork.id}
              w={shownWork}
              ds={ds}
              ix={ix}
              st={st}
              onClose={closeWork}
              watched={watchedSet.has(shownWork.id)}
              wished={wishSet.has(shownWork.id)}
              onToggleWatched={toggleWatched}
              onToggleWish={toggleWish}
              onRecOpen={switchWork}
              fromPick={fromPick}
              onRepick={pickToday}
            />
          ) : null}
        </Drawer>
              )}
              {toastMsg ? (
                <div className="gtoast" id="liveToast" role="status" aria-live="polite">
                  {toastMsg}
                </div>
              ) : null}
            </>,
            document.body
          )
        : null}
    </>
  );
}
