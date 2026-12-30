import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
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
import {HoverCard} from '@astryxdesign/core/HoverCard';
import {Popover} from '@astryxdesign/core/Popover';

import {
  OTT_KEY_STORE, makeIndex, primaryApp, ottOffers, freeOffers, ottNames,
  stateOf, hasSelection, info, altKicker, catTag, logoUrl, objParticle, topicParticle, roParticle,
  watchInfo, matchesQuery, stateCounts, top1Stats, mentionGap, mentionVerdict, isSearchUrl, classicReason,
} from './logic.js';
import {drawShareCard} from './ShareCard.js';
import {OttMark} from './Logos.jsx';

const SITE_URL = 'layr8x.github.io/genrank-ott';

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
  unnatural: '50% 20%',
  'fma-brotherhood': '50% 22%',
  'i-am-solo': '50% 46%',
  pinggyego: '50% 54%',
  'our-planet': '50% 3%',
  'running-man': '50% 24%',
};
const posterPos = (w) => POSTER_POS[w.id] || '50% 25%';

function PosterCard({w, rank, st, ix, onOpen, eager = false}) {
  const p = primaryApp(w);
  const wi = watchInfo(w, st, ix);
  const aria = `${w.title} — ${p.category_label} ${p.rank}위 · ${wi.where} · 자세히 보기`;
  const searchLink = isSearchUrl(wi.href);
  const goName = wi.actName || wi.short;
  const linkTitle = searchLink ? `${goName} 검색 결과 페이지로 이동` : `${goName}에서 작품 페이지 열기`;
  const linkAria = (wi.actKind === 'free' ? '유튜브에서 무료로 보기' : goName + '에서 바로보기') + (searchLink ? ' · OTT 검색 결과 페이지로 이동' : '');
  const availInner = (
    <>
      <span className={`pcard__dot pcard__dot--${wi.cls}`} aria-hidden="true" />
      <span className="pcard__where">{wi.where}</span>
    </>
  );
  return (
    <li className={`pcard pcard--${wi.cls}`} data-work={w.id} data-rank={p.rank} data-group={p.group} data-cat={p.category}>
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
              {p.category_label}
            </a>
            {w.year ? (
              <>
                <i className="pcard__sep" aria-hidden="true">
                  ·
                </i>
                <span>{w.year}</span>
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
                <span className="pcard__gotext">바로보기</span> <span aria-hidden="true">↗</span>
              </a>
            ) : null}
          </p>
        </div>
      </div>
    </li>
  );
}

/* ── v6 컴팩트 행 — 44×64 포스터 썸네일 · 제목 · 상태 점 + OTT 마크 · 1탭 바로보기 ── */
function Row({w, rank, st, ix, onOpen, eager = false, showCatRank = false}) {
  const p = primaryApp(w);
  const wi = watchInfo(w, st, ix);
  /* v6.3 — 행 우측은 상태 점 + 텍스트 한 가지만. 마크와 텍스트를 두 번 나열하던 중복을 없앴다. */
  const aria = `${w.title} — ${p.category_label} ${p.rank}위 · ${wi.where} · 자세히 보기`;
  /* v6.1 — 시청 버튼 링크는 OTT 검색 결과 페이지다(딥링크 없음). 제목·aria 로 정직하게 안내한다. */
  const searchLink = isSearchUrl(wi.href);
  const linkTitle = searchLink ? `${wi.short} 검색 결과 페이지로 이동` : `${wi.short}에서 작품 페이지 열기`;
  const linkAria =
    (wi.actKind === 'free' ? '유튜브에서 무료로 보기' : wi.short + '에서 바로보기') + (searchLink ? ' · OTT 검색 결과 페이지로 이동' : '');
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
    <li className={`row row--${wi.cls}`} data-work={w.id} data-rank={p.rank} data-group={p.group} data-cat={p.category}>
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
function DrawerContent({w, ds, ix, st, onClose, sheet = false}) {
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
  const searchLink = isSearchUrl(wi.href);
  const linkTitle = searchLink ? `${wi.actName || wi.short} 검색 결과 페이지로 이동` : `${wi.actName || wi.short}에서 작품 페이지 열기`;
  /* v6.4 — 드로어 버튼은 「바로보기」 같은 일반 말 대신 실제로 열리는 플랫폼 이름을 그대로 쓴다: 넷플릭스 ↗ · 티빙 ↗ */
  const goLabel = wi.actName || (wi.actKind === 'free' ? '유튜브' : '바로보기');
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
    return (
      <a
        key={o.ott + oi}
        className={'dw__also' + (free ? ' dw__also--free' : '')}
        href={o.url}
        target="_blank"
        rel="noopener noreferrer"
        title={isSearchUrl(o.url) ? `${nm} 검색 결과 페이지로 이동` : `${nm}에서 작품 페이지 열기`}
        aria-label={`${nm}에서 열기${isSearchUrl(o.url) ? ' · 검색 결과 페이지로 이동' : ''}`}
      >
        <OttMark k={o.ott} size={13} className="dw__alsomark" />
        {nm} <span aria-hidden="true">↗</span>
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
          <div className={`dw__verdict dw__verdict--${i.cls}`} data-verdict="">
            <Badge variant={bv} label={vk} />
            <span className="dw__verdict-v">{wi.where}</span>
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
                aria-label={`${w.title} — ${goLabel}에서 보기${searchLink ? ' · OTT 검색 결과 페이지로 이동' : ''}`}
              >
                {goLabel} <span aria-hidden="true">↗</span>
              </a>
            ) : null}
            {alsoLinks}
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
          <a href={`w/${w.id}/index.html`}>작품 페이지 →</a>
        </p>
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
  const [query, setQuery] = useState('');
  const [allOpen, setAllOpen] = useState(false);
  const [openId, setOpenId] = useState(null);
  const [shareMsg, setShareMsg] = useState('');
  const [shareBusy, setShareBusy] = useState(false);
  const [nativeOk, setNativeOk] = useState(false);
  const [imgTick, setImgTick] = useState(0);

  const imgsRef = useRef({});
  const fontsPromise = useRef(null);
  const lastWork = useRef(null);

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
      if (!hasSelection(st) && status === 'all') return true;
      const s = stateOf(w, st, ix.OTT);
      if (status === 'all') return true;
      if (status === 'watch') return s === 'on';
      if (status === 'free') return s === 'free';
      if (status === 'miss') return s === 'off';
      return true;
    },
    [st, status, ix]
  );

  /* v6.1 — 검색어가 있으면 44편 전체에서 먼저 검색 결과 집합을 만들고,
     빠른 필터 카운트(전체·볼 수 있음·무료·못 봄)는 그 검색 결과 안에서 센다. */
  const searchBase = useMemo(
    () => (searching ? ds.works.filter((w) => matchesQuery(w, q, ix)) : []),
    [searching, ds, q, ix]
  );
  const searchCounts = useMemo(() => (searching ? stateCounts(searchBase, st, ix) : null), [searching, searchBase, st, ix]);
  const pillCounts = searching ? searchCounts : {total: top1.length, watch: countsTop1.watch, free: countsTop1.free, miss: countsTop1.miss};

  /* 9편 목록 — 검색어가 있으면 44편 전체의 검색 결과 안에서 빠른 필터를 적용한다 */
  const listRows = useMemo(() => {
    if (searching) {
      return searchBase
        .filter((w) => statusOk(w))
        .sort((a, b) => primaryApp(a).rank - primaryApp(b).rank || catIdx(a) - catIdx(b));
    }
    return top1.filter((w) => statusOk(w));
  }, [searching, searchBase, top1, statusOk, q, ix, catIdx]);

  const listScope = searching ? '검색 결과' : status === 'all' ? '이번 주 1위' : status === 'watch' ? '볼 수 있는 1위' : status === 'free' ? '무료로 볼 수 있는 1위' : '볼 수 없는 1위';

  /* 44편 전체 목록 */
  const allRows = useMemo(() => {
    return ds.works
      .filter((w) => (group === 'all' || primaryApp(w).group === group) && statusOk(w) && matchesQuery(w, q, ix))
      .sort((a, b) => primaryApp(a).rank - primaryApp(b).rank || catIdx(a) - catIdx(b));
  }, [ds, group, statusOk, q, ix, catIdx]);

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

  /* ── 화면 읽어 주기 ── */
  useEffect(() => {
    const el = document.getElementById('srStatus');
    if (!el) return;
    const n = countsTop1;
    const tail = ` 목록에 ${listRows.length}편 보임.`;
    let msg;
    if (st.none) msg = `구독 없음으로 선택했어요. 유튜브에서 무료로 볼 수 있는 1위 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else if (!st.otts.length) msg = `OTT 선택을 비웠어요. 국내 OTT 전체 기준으로 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
    else msg = `${st.otts.map((k) => ix.OTT_NAME[k]).join(', ')} 선택. 1위 ${top1.length}편 가운데 볼 수 있는 1위 ${n.watch}편, 유튜브 무료 ${n.free}편, 볼 수 없는 1위 ${n.miss}편.${tail}`;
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
      ? st.otts.map((k) => ix.OTT_NAME[k]).join(' · ') + ' 기준'
      : '전체 OTT';
    const unit = st.none ? '편 무료로 볼 수 있어요' : '편 볼 수 있어요';
    const selNames = st.otts.map((k) => ix.OTT_NAME[k]).join(' · ');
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

  const dockHint = st.none
    ? '구독 없음 선택 중'
    : st.otts.length
    ? st.otts.map((k) => ix.OTT_NAME[k]).join(' · ') + ' 선택 중'
    : '내 OTT 선택';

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
    return {
      scope: scopeText, watch, free, miss, total: top1.length, rows,
      week: ds.meta.week_label, site: SITE_URL,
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
    setShareMsg('이미지 카드를 만드는 중이에요…');
    ensureFonts().then(() => {
      drawShareCard(cv, shareModel, imgsRef.current);
      cv.toBlob((blob) => {
        setShareBusy(false);
        if (!blob) {
          setShareMsg('이미지 저장에 실패했어요. 다시 한 번 눌러 주세요.');
          toast({body: '이미지 저장에 실패했어요. 다시 한 번 눌러 주세요.', type: 'error'});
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
        setShareMsg(`결과 이미지를 저장했어요 (${fname}).`);
        toast({body: `결과 이미지를 저장했어요 · ${fname}`});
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
      setShareMsg(ok ? '결과를 복사했어요. 붙여넣어 공유해 보세요.' : '복사가 막혔어요. 결과 이미지 저장을 눌러 주세요.');
      toast({body: ok ? '결과를 복사했어요' : '복사가 막혔어요 — 결과 이미지로 저장해 주세요', type: ok ? 'info' : 'error'});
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
    setQuery('');
  };

  /* ── 목록 빈 상태 ── */
  const emptyInfo = useMemo(() => {
    if (listRows.length) return null;
    const names = st.otts.map((k) => ix.OTT_NAME[k]);
    let title, txt;
    if (searching) {
      title = `「${query.trim()}」에 맞는 작품이 없어요`;
      txt = '제목이나 장르를 다르게 입력하거나 검색어를 지워 보세요.';
    } else if (st.none && status === 'watch') {
      title = '구독 없이 볼 수 있는 1위가 없어요';
      txt = '유튜브 무료를 눌러 무료로 볼 수 있는 작품을 확인해 보세요.';
    } else if (names.length && status === 'watch') {
      title = names.join(' · ') + '에서는 볼 수 있는 1위가 없어요';
      txt = 'OTT를 바꾸거나 조건을 전체로 돌려 보세요.';
    } else if (names.length && status === 'miss') {
      title = names.join(' · ') + '에서 못 보는 1위가 없어요';
      txt = '고른 OTT만으로 1위를 모두 볼 수 있어요.';
    } else {
      title = '이 조건에 맞는 작품이 없어요';
      txt = '조건을 “전체”로 돌려 보세요.';
    }
    return {title, txt};
  }, [listRows.length, st, status, q, query, ix, searching]);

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

  return (
    <>
      <section className="dash" id="top" aria-labelledby="h1">
        <div className="wrap dash__in">
          <div className="dash__mast">
            <p className="dash__eyebrow">
              <span>
                <b>{weekCompact}</b>
              </span>
            </p>
            <h1 className="dash__h1" id="h1">
              AI 6곳이 꼽은 1위
            </h1>
            <p className="dash__sub">내 OTT를 고르면 못 보는 작품이 바로 보여요.</p>
          </div>
          <div className="dash__score">
            <p className="score__kicker">
              <StatusDot variant={st.otts.length && countsTop1.watch ? 'success' : st.none ? 'warning' : 'success'} label="지금 기준" />
              <span id="verdictScope">{verdict.scopeLabel}</span>
              <Popover
                label="편수 세는 방법"
                placement="below"
                alignment="end"
                content={
                  <div className="pinfo">
                    <p className="pinfo__t">이 숫자는 이렇게 세요</p>
                    <ul className="pinfo__list">
                      <li>
                        <b>볼 수 있어요</b> — 내 OTT 구독으로 바로 볼 수 있는 1위 (점 초록)
                      </li>
                      <li>
                        <b>유튜브 무료</b> — 구독 없이도 유튜브에서 무료로 볼 수 있는 1위 (점 빨강)
                      </li>
                      <li>
                        <b>못 봄</b> — 내 OTT에는 없는 1위. 어디에 있는지 옆에 마크로 알려 드려요 (점 회색)
                      </li>
                    </ul>
                    <p className="pinfo__n">
                      OTT별로: {perOttLine}. 구독 없이 볼 수 있는 1위는 {heroStats.freeOnly}편(유튜브 무료)
                      {heroStats.singleOtt ? ` · 한 OTT에만 있는 1위 ${heroStats.singleOtt}편` : ''}
                      {avgAgeLabel ? ` · ${avgAgeLabel}` : ''}.
                    </p>
                    {classicLine ? <p className="pinfo__why" id="classicWhy">{classicLine}</p> : null}
                    <p className="pinfo__n">시청 정보는 {ds.meta.availability_verified_at} 확인 기준이에요.</p>
                  </div>
                }
              >
                <button type="button" className="score__info" aria-label="편수 세는 방법 보기">
                  ?
                </button>
              </Popover>
              {avgAgeLabel ? (
                <span className="score__age" id="heroAge" title="1위 9편의 방영 연도를 평균 낸 나이예요">
                  {avgAgeLabel}
                </span>
              ) : null}
            </p>
            <p className="score" id="liveCount" aria-live="polite" aria-atomic="true">
              <span className="score__big tabular" id="verdictBig" key={verdict.big}>
                {verdict.big}
              </span>
              <span className="score__of tabular">
                /<span id="verdictTotal">{verdict.total}</span>
              </span>
              <span className="score__unit sr-only" id="verdictUnit">
                {verdict.unit}
              </span>
            </p>
            <div className="score__gauge" id="verdictGauge" role="img" aria-label={gaugeLabel}>
              {gauge.map((g) => (
                <i
                  key={g.id}
                  className="score__seg"
                  data-state={g.state}
                  data-work={g.id}
                  title={`${g.rank}위 「${g.title}」 — ${g.state === 'on' ? '볼 수 있어요' : g.state === 'free' ? '유튜브에서 무료' : '못 봄'}`}
                />
              ))}
            </div>
            <p className="score__break tabular swap" id="verdictBreak" key={`sum-${verdict.summary}`}>
              {verdict.summary}
            </p>
            <p className="score__hint swap" id="verdictHint" key={`hint-${verdict.hint}`}>
              {verdict.hint}
            </p>
          </div>
        </div>
      </section>

      <section className="board" id="list" aria-labelledby="listScope">
        <div className="wrap">
          <div className="ott">
            <p className={'ott__hint' + (!st.otts.length && !st.none ? ' ott__hint--cta' : '')} id="dockHint">
              {!st.otts.length && !st.none ? <span className="ott__hintdot" aria-hidden="true" /> : null}
              {dockHint}
            </p>
            <div className="chips" id="ottChips">
              <ToggleButtonGroup label="내 OTT 선택" type="multiple" value={chipValues} onChange={onChips} size="sm">
                <ToggleButton value="all" label="전체" tooltip="모든 OTT 기준으로 보기">
                  전체
                </ToggleButton>
                {ix.OTT.map((k) => (
                  <ToggleButton key={k} value={k} label={ix.OTT_NAME[k]} tooltip={`${ix.OTT_NAME[k]}에서 볼 수 있는 작품만 (여러 곳 함께 선택 가능)`}>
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

          <div className="bar">
            <div id="quickFilter">
              <SegmentedControl label="빠른 필터" value={status} onChange={setStatus} size="sm">
                <SegmentedControlItem value="all" label={`전체 (${pillCounts.total})`} />
                <SegmentedControlItem value="watch" label={`볼 수 있음 (${pillCounts.watch})`} />
                <SegmentedControlItem value="free" label={`무료 (${pillCounts.free})`} />
                <SegmentedControlItem value="miss" label={`못 봄 (${pillCounts.miss})`} />
              </SegmentedControl>
            </div>
            <div className="bar__search" id="searchBox">
              <TextInput label="제목 또는 장르로 찾기" isLabelHidden type="search" placeholder="제목 또는 장르 검색…" value={query} onChange={setQuery} />
            </div>
          </div>

          <div className="rowshead">
            <h2 className="rowshead__t">
              <span id="listScope">{listScope}</span> <span className="rowshead__n" id="listCount">{listRows.length}편</span>
            </h2>
            {searching ? (
              <button type="button" className="linkbtn" onClick={() => setQuery('')}>
                검색 지우기 ×
              </button>
            ) : null}
          </div>
          {searching ? (
            <ol className="rows" id="topGrid" aria-label="검색 결과">
              {listRows.map((w, idx) => (
                <Row key={w.id} w={w} rank={idx + 1} showCatRank st={st} ix={ix} onOpen={setOpenId} eager={idx === 0} />
              ))}
            </ol>
          ) : (
            <ul className="cards" id="topGrid" aria-label="이번 주 1위 작품 목록">
              {listRows.map((w) => {
                const rk = listRanks[w.id] || 1;
                return <PosterCard key={w.id} w={w} rank={rk} st={st} ix={ix} onOpen={setOpenId} eager={rk === 1} />;
              })}
            </ul>
          )}
          <div id="emptySlot">
            {emptyInfo ? (
              <div className="empty" id="empty">
                <p className="empty__title">{emptyInfo.title}</p>
                <p className="empty__txt">{emptyInfo.txt}</p>
                <div className="empty__actions">
                  <Button variant="secondary" size="sm" label="조건 지우기" onClick={resetFilters}>
                    조건 지우기
                  </Button>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      </section>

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
              <p className="sec__lede">위 9편 말고도 {ds.works.length - top1.length}편이 더 있어요. 펼치면 분야별로 찾고 바로 볼 수 있어요.</p>
            </div>
            <Button id="allToggle" variant="secondary" size="md" label={allOpen ? '전체 44편 접기' : '전체 44편 보기'} aria-expanded={allOpen} aria-controls="allPanel" onClick={() => setAllOpen((o) => !o)}>
              {allOpen ? `전체 ${ds.works.length}편 접기 ↑` : `전체 ${ds.works.length}편 보기 ↓`}
            </Button>
          </div>
          {allOpen ? (
            <div id="allPanel">
              <div className="allbar">
                <div id="allGroups">
                  <SegmentedControl label="분야" value={group} onChange={setGroup} size="sm">
                    <SegmentedControlItem value="all" label={`전체 ${ds.works.length}`} />
                    {ds.groups.map((g) => (
                      <SegmentedControlItem key={g.key} value={g.key} label={g.label} />
                    ))}
                  </SegmentedControl>
                </div>
                <span className="allbar__count tabular" id="allCount">
                  {allRows.length}편
                </span>
              </div>
              <ol className="rows rows--all" id="allGrid" aria-label={`전체 ${ds.works.length}편 목록`}>
                {allRows.map((w, idx) => (
                  <Row key={w.id} w={w} rank={idx + 1} showCatRank st={st} ix={ix} onOpen={setOpenId} />
                ))}
              </ol>
              {allRows.length === 0 ? <p className="note">이 분야·조건에 맞는 작품이 없어요.</p> : null}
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

      <section className="sec sec--rule share" id="sharecard" aria-labelledby="shareTitle" data-site-url={SITE_URL}>
        <div className="wrap">
          <div id="shareApp">
            <div className="share__in">
              <div className="share__prev">
                <canvas className="share__canvas" id="shareCanvas" width="1080" height="1350" role="img" aria-label="내 OTT 결과를 담은 공유 카드 미리보기" />
              </div>
              <div className="share__body">
                <p className="eyebrow">
                  <span className="eyebrow__no">03</span>결과 저장
                </p>
        <h2 className="sec__title" id="shareTitle">
          지금 고른 OTT 결과를 이미지 카드로 저장해요
        </h2>
        <p className="share__line" id="shareLine">
          <span className="share__scope">{shareModel.scope}</span> {shareModel.total}편 가운데 <strong>{shareModel.watch}편은 지금 볼 수 있고</strong>
          {shareModel.free ? `, ${shareModel.free}편은 유튜브에서 무료` : ''}
          {shareModel.miss ? ` · ${shareModel.miss}편은 볼 수 없어요` : ''}
          {hasSelection(st) ? ' — 필터를 바꾸면 카드도 바로 바뀌어요.' : ' — OTT를 고르면 ‘내 OTT: 넷플릭스’처럼 바로 바뀌어요.'}
        </p>
        <p className="share__help" id="shareHelp">
          SNS에 올리는 인증 카드예요. 지금 고른 OTT 기준으로 “몇 편 볼 수 있나”와 1위 9편 목록이 이미지 한 장에 그대로 담겨요.
        </p>
        <div className="share__acts">
          <Button id="shareSave" variant="primary" label="결과 이미지 저장 (SNS 공유용) · PNG 1080×1350" onClick={downloadCard} isLoading={shareBusy}>
            결과 이미지 저장 <span>SNS 공유용 · PNG 1080×1350</span>
          </Button>
          <Button id="shareCopy" variant="secondary" label="결과 글 복사" onClick={copyCard}>
            결과 글 복사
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
            </div>
          </div>
        </div>
      </section>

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
