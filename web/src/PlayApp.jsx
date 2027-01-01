import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import PRICING from './ott_pricing.json';
import {won, computeReceipt, computeCancelSim, cancelTargets} from './receipt.js';
import {makeIndex, primaryApp} from './logic.js';
import {useStore, effective} from './store.js';
import {IconBattle, IconTimer, IconCoins, IconFlame, IconCheck} from './icons.jsx';
import {
  BATTLE_KEY, WATCHLOG_KEY, SAVINGS_KEY, LEGACY_WISH_KEY, LEGACY_WATCHED_KEY, PLAY_EVENT, GOAL_OPTIONS,
  kstStamp, kstIso, readRaw, readJson,
  loadBattle, saveBattle, initialSeed, battlePlan, judgeBattle, updateBattle, toggleFavorite,
  loadWatchlog, saveWatchlog, toggleWatched, setGoal, breakevenModel, watchList,
  loadSavings, saveSavings, toggleCanceled, cancelYearly, syncWeeklyPicks, unionIds, weeklyReport, streakView,
  battleDiagnosis,
} from './play.js';

/* v15 — 「오늘의 놀이 · 내 기록」 React 아일랜드.
   영수증·파레토/교체 비교 줄 바로 아래, 부록 바로 위. 세 탭 전부 1탭 놀이:
   ① 10초 배틀(3번 탭 → AI 일치율·오늘의 1편) ② 본전 타이머([봤어요] 1탭 → 편당 단가 하락)
   ③ 누적 절약(해지했어요 1탭 → 연 절약 합산) · 주간 내 기록 리포트.
   v16 — 이모지 아이콘 0: 탭·버튼·배지는 단색 1.5px 라인 SVG(icons.jsx)만 쓴다.
   scripts/play.py 의 play_ssr() 와 같은 DOM·문장. */

const TABS = [
  {key: 'battle', label: '10초 배틀', Icon: IconBattle},
  {key: 'timer', label: '본전 타이머', Icon: IconTimer},
  {key: 'savings', label: '누적 절약', Icon: IconCoins},
];
const WEEK_REFRESH = '매주 월요일 06:00 자동 비교';

function emit() {
  try {
    window.dispatchEvent(new Event(PLAY_EVENT));
  } catch (e) {
    /* ignore */
  }
}

function idList(key) {
  const v = readJson(key);
  return Array.isArray(v) ? v.filter((x) => typeof x === 'string') : [];
}

const fmtScore = (s) => Number(s).toFixed(1);
const dotsFor = (n) => [0, 1, 2].map((i) => (i < n ? '●' : '○')).join(' ');

export default function PlayApp({ds}) {
  const ix = useMemo(() => makeIndex(ds), [ds]);
  const store = useStore();
  const st = useMemo(() => effective(store), [store]);
  const selList = useMemo(() => ix.OTT.filter((k) => (st.none ? false : st.otts.indexOf(k) >= 0)), [ix, st]);
  const selKey = selList.join(',') || 'all';
  const weekStart = ds.meta.week_start || '';
  const weekLabel = ds.meta.week_label || '';
  const [monthKey] = useState(() => kstStamp(Date.now()).month);
  const todayStr = useMemo(() => kstStamp(Date.now()).date, []);

  /* v18.0 — 무죄 [본전 회수 모드]면 본전 타이머 탭부터 열고, 판결 모드 배지를 머리에 띄운다. */
  const [tab, setTab] = useState(() => (store.verdict === 'innocent' ? 'timer' : 'battle'));
  const [battle, setBattle] = useState(() => loadBattle());
  const [watchlog, setWatchlog] = useState(() => loadWatchlog(monthKey));
  const [savings, setSavings] = useState(() => loadSavings());
  const [legacy, setLegacy] = useState(() => ({wish: idList(LEGACY_WISH_KEY), watched: idList(LEGACY_WATCHED_KEY)}));
  const [seed, setSeed] = useState(() => initialSeed(ds, selList));
  const [picks, setPicks] = useState([]);
  const mounted = useRef(false);

  useEffect(() => {
    if (store.playTab) setTab(store.playTab);
  }, [store.playTab]);

  /* 내 OTT 선택이 바뀌면 새 배틀 — 그 선택의 작품 풀에서 새 짝 */
  useEffect(() => {
    setSeed(initialSeed(ds, selList));
    setPicks([]);
  }, [ds, selKey]); // eslint-disable-line react-hooks/exhaustive-deps

  /* 부록 퀴즈 완료·다른 아일랜드 변화 → 저장값 다시 읽기 */
  useEffect(() => {
    const reload = () => {
      setBattle(loadBattle());
      setWatchlog(loadWatchlog(monthKey));
      setSavings(loadSavings());
      setLegacy({wish: idList(LEGACY_WISH_KEY), watched: idList(LEGACY_WATCHED_KEY)});
    };
    window.addEventListener(PLAY_EVENT, reload);
    window.addEventListener('storage', reload);
    return () => {
      window.removeEventListener(PLAY_EVENT, reload);
      window.removeEventListener('storage', reload);
    };
  }, [monthKey]);

  /* 달이 바뀐 기록은 첫 방문에 새 달로 넘겨 저장한다 (이전 달은 히스토리로) */
  useEffect(() => {
    if (mounted.current) return;
    mounted.current = true;
    const raw = readJson(WATCHLOG_KEY);
    if (raw && typeof raw === 'object' && raw.month && raw.month !== monthKey) {
      saveWatchlog(watchlog);
    }
    /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, []);

  const rounds = useMemo(() => battlePlan(ds, selList, seed), [ds, selKey, seed]); // eslint-disable-line react-hooks/exhaustive-deps
  const finished = picks.length >= 3;
  const result = useMemo(() => (finished ? judgeBattle(ds, rounds, picks) : null), [ds, rounds, picks, finished]);
  const diag = useMemo(() => (finished ? battleDiagnosis(ds, picks) : null), [ds, picks, finished]);
  const timer = useMemo(() => breakevenModel(ds, PRICING, selList, watchlog), [ds, selList, watchlog]);
  const list = useMemo(() => watchList(ds, selList, watchlog, battle.favorites), [ds, selList, watchlog, battle.favorites]);

  const rcpt = useMemo(() => computeReceipt(ds, PRICING, {otts: selList, none: !!st.none}), [ds, selList, st.none]);
  const simModel = useMemo(() => computeCancelSim(ds, PRICING, {otts: selList, none: !!st.none}, store.sim), [ds, selList, st.none, store.sim]);
  const targets = useMemo(() => {
    if (store.sim && store.sim.length && simModel) return cancelTargets(rcpt, simModel);
    return st.none ? [] : selList;
  }, [store.sim, simModel, rcpt, st.none, selList]);

  const mineIds = useMemo(
    () => unionIds(battle.favorites, Object.keys(watchlog.watched), legacy.wish, legacy.watched),
    [battle.favorites, watchlog.watched, legacy]
  );
  const report = useMemo(() => weeklyReport(ds, mineIds, weekLabel, WEEK_REFRESH), [ds, mineIds, weekLabel]);
  const streak = useMemo(() => streakView(savings, weekStart), [savings, weekStart]);
  const savedTotal = cancelYearly(savings.canceled);

  /* 주간 내 기록 스냅샷(weeklyPicks) — 내 찜·시청작이 생기면 이번 주 칸에 남긴다 */
  useEffect(() => {
    if (!weekStart || !mineIds.length) return;
    const cur = (savings.weeklyPicks[weekStart] || []).slice().sort().join('|');
    const next = mineIds.slice().sort().join('|');
    if (cur === next) return;
    const ns = syncWeeklyPicks(savings, weekStart, mineIds);
    saveSavings(ns);
    setSavings(ns);
  }, [weekStart, mineIds, savings]);

  /* ── ① 배틀 ── */
  const onPick = useCallback(
    (side) => {
      if (picks.length >= 3) return;
      const pair = rounds[picks.length];
      const next = [...picks, pair[side]];
      if (next.length === 3) {
        const judged = judgeBattle(ds, rounds, next);
        const nb = updateBattle(battle, judged, kstIso());
        saveBattle(nb);
        setBattle(nb);
        emit();
      }
      setPicks(next);
    },
    [picks, rounds, ds, battle]
  );
  const onAgain = useCallback(() => {
    setSeed((s) => (s + 1) >>> 0);
    setPicks([]);
  }, []);
  const onFav = useCallback(() => {
    if (!result) return;
    const nb = toggleFavorite(battle, result.top);
    saveBattle(nb);
    setBattle(nb);
    emit();
  }, [battle, result]);
  const onSeen = useCallback(() => {
    if (!result) return;
    const next = toggleWatched(watchlog, result.top, todayStr);
    saveWatchlog(next);
    setWatchlog(next);
    emit();
  }, [watchlog, result, todayStr]);

  /* ── ② 본전 타이머 ── */
  const onToggleWatch = useCallback(
    (id) => {
      const next = toggleWatched(watchlog, id, todayStr);
      saveWatchlog(next);
      setWatchlog(next);
      emit();
    },
    [watchlog, todayStr]
  );
  const onGoal = useCallback(
    (g) => {
      const next = setGoal(watchlog, g);
      saveWatchlog(next);
      setWatchlog(next);
      emit();
    },
    [watchlog]
  );

  /* ── ③ 누적 절약 ── */
  const onCancel = useCallback(
    (ott, monthly) => {
      const next = toggleCanceled(savings, ott, monthly, kstIso());
      saveSavings(next);
      setSavings(next);
      emit();
    },
    [savings]
  );

  const onTabKey = useCallback(
    (e) => {
      const i = TABS.findIndex((t) => t.key === tab);
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        const n = TABS[(i + (e.key === 'ArrowRight' ? 1 : TABS.length - 1)) % TABS.length];
        setTab(n.key);
        const el = document.getElementById(`playTab-${n.key}`);
        if (el) el.focus();
      }
    },
    [tab]
  );

  const tabBtn = (t) => (
    <button
      key={t.key}
      type="button"
      role="tab"
      id={`playTab-${t.key}`}
      className={'todayplay__tab' + (tab === t.key ? ' is-on' : '')}
      aria-selected={tab === t.key}
      aria-controls={`playPanel-${t.key}`}
      tabIndex={tab === t.key ? 0 : -1}
      data-play-tab={t.key}
      onClick={() => setTab(t.key)}
    >
      <t.Icon size={15} />
      <span className="todayplay__tabl">{t.label}</span>
    </button>
  );

  /* ══ ① 배틀 본문 ══ */
  let battleBody;
  if (!finished) {
    const pair = rounds[picks.length] || [];
    const card = (wid, side, idx) => {
      const w = ix.workById[wid];
      if (!w) return null;
      const p = primaryApp(w);
      const dots = (w.ott_keys || []).filter((k) => selList.indexOf(k) >= 0);
      return (
        <button
          key={wid + side}
          type="button"
          className="todayplay__card"
          data-play-card={side}
          data-work={wid}
          aria-label={`${w.title} — ${p.category_label}${w.year ? ' ' + w.year : ''} · 이 작품 고르기`}
          onClick={() => onPick(idx)}
        >
          <span className="todayplay__poster">
            {w.poster ? (
              <img src={w.poster} alt={`「${w.title}」 포스터`} width="250" height="375" loading="lazy" decoding="async" draggable="false" />
            ) : (
              <span className="todayplay__posterph" aria-hidden="true">
                {p.category_label}
              </span>
            )}
          </span>
          <span className="todayplay__ctitle">{w.title}</span>
          <span className="todayplay__cmeta">
            {p.category_label}
            {w.year ? ` · ${w.year}` : ''}
          </span>
          {dots.length ? (
            <span className="todayplay__cdots">
              {dots.map((k) => (
                <span key={k} className="todayplay__cot">
                  <i className={`chip__dot chip__dot--${k}`} aria-hidden="true" />
                  {ix.OTT_NAME[k]}
                </span>
              ))}
            </span>
          ) : null}
        </button>
      );
    };
    battleBody = (
      <>
        <p className="todayplay__hint">AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!</p>
        <p className="todayplay__dots" data-play-dots={picks.length} aria-label={`3판 중 ${picks.length}판`}>
          <span aria-hidden="true">{dotsFor(picks.length)}</span>
          <span className="todayplay__dotsn" aria-hidden="true">
            {picks.length + 1}/3
          </span>
        </p>
        <div className="todayplay__cards">
          {card(pair[0], 'a', 0)}
          {card(pair[1], 'b', 1)}
          <span className="todayplay__vs" aria-hidden="true">
            VS
          </span>
        </div>
      </>
    );
  } else {
    const w = ix.workById[result.top];
    const p = primaryApp(w);
    const seen = !!watchlog.watched[result.top];
    const fav = battle.favorites.indexOf(result.top) >= 0;
    battleBody = (
      <div className="todayplay__result" data-play-result data-play-top={result.top}>
        <p className="todayplay__rk">AI 6곳과 취향 일치율</p>
        <p className="todayplay__rate" data-play-rate={result.rate === null ? 'none' : String(result.rate)}>
          {result.rate === null ? <b>—</b> : <><b>{result.rate}</b><span>%</span></>}
        </p>
        <p className="todayplay__rsub" data-play-rsub>
          {result.comparable ? `3판 중 ${result.matched}판 일치` : '3판 모두 점수 동점'}
          {result.ties ? ` · 동점 ${result.ties}판 제외` : ' · AI 우위 = GenRank 지수 높은 쪽'}
        </p>
        <hr className="todayplay__rule" />
        <p className="todayplay__topk">오늘의 1편</p>
        <div className="todayplay__top">
          {w.poster ? (
            <img className="todayplay__topposter" src={w.poster} alt={`「${w.title}」 포스터`} width="60" height="90" loading="lazy" decoding="async" />
          ) : (
            <span className="todayplay__topposter todayplay__posterph" aria-hidden="true">
              {p.category_label}
            </span>
          )}
          <div className="todayplay__topinfo">
            <p className="todayplay__toptitle">{w.title}</p>
            <p className="todayplay__topmeta">
              <span>
                {p.category_label} {p.rank}위
              </span>
              <span>
                {' '}
                · 지수 {fmtScore(p.score)}
                {w.year ? ` · ${w.year}` : ''}
              </span>
            </p>
            <a className="todayplay__src" href={w.genrank_url || p.genrank_url} target="_blank" rel="noopener noreferrer" data-genrank-link="work">
              GenRank 원문 ↗
            </a>
          </div>
        </div>
        <div className="todayplay__acts">
          <button type="button" className={'todayplay__btn todayplay__btn--ink' + (seen ? ' is-on' : '')} data-play-seen aria-pressed={seen} onClick={onSeen}>
            {seen ? <><IconCheck size={14} /> 봤어요</> : '이거 봤어요'}
          </button>
          <button type="button" className={'todayplay__btn' + (fav ? ' is-on' : '')} data-play-fav aria-pressed={fav} onClick={onFav}>
            {fav ? <><IconCheck size={14} /> 찜</> : '찜'}
          </button>
          <button type="button" className="todayplay__btn todayplay__btn--ghost" data-play-again onClick={onAgain}>
            한 판 더
          </button>
        </div>
        {seen ? (
          <p className="todayplay__seennote" data-play-seennote>
            <span>{timer.count > 0 ? `이달 편당 ${won(timer.unit)}` : '봤어요 기록됨'}</span>
            <button type="button" className="todayplay__linkbtn" data-play-go-timer onClick={() => setTab('timer')}>
              본전 타이머에서 보기 →
            </button>
          </p>
        ) : null}
        {battle.sets > 0 ? (
          <p className="todayplay__cum" data-play-cum>
            누적 {battle.rounds}판 · 평균 AI 일치율 {battle.avg === null ? '—' : `${battle.avg}%`}
          </p>
        ) : null}
        {diag ? (
          <div className="todayplay__diag" data-play-diag data-play-diff={diag.diff}>
            <p className="todayplay__diagk">내 선택 vs AI 편향 진단</p>
            <p className="todayplay__diagt" data-play-diagt>{diag.text}</p>
            <p className="todayplay__diagd" data-play-diagd>{diag.detail}</p>
          </div>
        ) : null}
      </div>
    );
  }

  /* ══ ② 본전 타이머 본문 ══ */
  const timerBody = (
    <>
      <p className="todayplay__k">이달 편당 단가</p>
      {timer.count > 0 ? (
        <p className="todayplay__big">
          <b data-play-unit>{won(timer.unit)}</b>
        </p>
      ) : (
        <p className="todayplay__big todayplay__big--empty" data-play-unit-empty>
          <b>아직 본 작품 없음</b>
        </p>
      )}
      <p className="todayplay__bigsub" data-play-unitsub>
        {timer.count > 0 ? `월 ${won(timer.monthly)} ÷ ${timer.count}편` : timer.monthly > 0 ? `1편 보면 ${won(timer.monthly)}` : '구독 중인 OTT가 없어요 · 월 ₩0'}
      </p>
      <div className="todayplay__goal">
        <span className="todayplay__goalk">본전 목표</span>
        <div className="todayplay__goalopts" role="group" aria-label="본전 목표 편수">
          {GOAL_OPTIONS.map((g) => (
            <button
              key={g}
              type="button"
              className={'todayplay__goalbtn' + (timer.goal === g ? ' is-on' : '')}
              data-play-goal={g}
              aria-pressed={timer.goal === g}
              onClick={() => onGoal(g)}
            >
              {g}편
            </button>
          ))}
        </div>
      </div>
      <div className="todayplay__bar" role="progressbar" aria-valuemin="0" aria-valuemax={timer.goal} aria-valuenow={Math.min(timer.count, timer.goal)} aria-label="이달 본전 목표 진행" data-play-progress={timer.pct}>
        <i style={{width: `${timer.pct}%`}} />
      </div>
      <p className="todayplay__goaltext" data-play-goaltext>
        {timer.goalText}
      </p>
      {timer.ottRows.length ? (
        <>
          <hr className="todayplay__rule" />
          <p className="todayplay__subk">OTT별 본전 현황</p>
          <ul className="todayplay__ottlist">
            {timer.ottRows.map((r) => (
              <li key={r.key} data-play-ottrow={r.key}>
                <span className="todayplay__ottname">
                  <i className={`chip__dot chip__dot--${r.key}`} aria-hidden="true" />
                  {r.text}
                </span>
                <span className="todayplay__ottbar" aria-hidden="true">
                  <i style={{width: `${r.pct}%`}} />
                </span>
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p className="todayplay__note">위에서 내 OTT를 고르면 OTT별 본전을 계산해요.</p>
      )}
      <hr className="todayplay__rule" />
      <p className="todayplay__subk">
        내 OTT 작품 <b className="todayplay__subc">{list.length}편</b>
      </p>
      {list.length === 0 ? (
        <p className="todayplay__note" data-play-empty="watch">고른 OTT가 없어요 — 위 OTT 칩에서 내 OTT를 고르면 여기에 떠요. <a className="todayplay__linkbtn" href="#top" data-play-goto-ott>내 OTT 고르기 ↑</a></p>
      ) : null}
      <ul className="todayplay__wlist">
        {list.map((w) => {
          const p = primaryApp(w);
          const on = !!watchlog.watched[w.id];
          return (
            <li key={w.id} className={'todayplay__wrow' + (on ? ' is-on' : '')} data-play-wrow={w.id}>
              {w.poster ? (
                <img className="todayplay__wthumb" src={w.poster} alt="" width="32" height="48" loading="lazy" decoding="async" />
              ) : (
                <span className="todayplay__wthumb todayplay__posterph" aria-hidden="true" />
              )}
              <span className="todayplay__wmeta">
                <b>{w.title}</b>
                <i>
                  {p.category_label}
                  {w.year ? ` · ${w.year}` : ''}
                </i>
              </span>
              <button
                type="button"
                className={'todayplay__seenbtn' + (on ? ' is-on' : '')}
                data-play-watch={w.id}
                aria-pressed={on}
                aria-label={`${w.title} ${on ? '봤어요 취소' : '봤어요 표시'}`}
                onClick={() => onToggleWatch(w.id)}
              >
                {on ? <><IconCheck size={13} /> 봤어요</> : '봤어요'}
              </button>
            </li>
          );
        })}
      </ul>
    </>
  );

  /* ══ ③ 누적 절약 · 주간 리포트 본문 ══ */
  const canceledMap = {};
  savings.canceled.forEach((c) => (canceledMap[c.ott] = c));
  const cancelRows = [];
  targets.forEach((k) => {
    cancelRows.push({key: k, name: ix.OTT_NAME[k] || k, fee: PRICING.otts[k] ? Number(PRICING.otts[k].price) : 0});
  });
  savings.canceled.forEach((c) => {
    if (!cancelRows.some((r) => r.key === c.ott)) cancelRows.push({key: c.ott, name: ix.OTT_NAME[c.ott] || c.ott, fee: c.monthly});
  });
  const savingsBody = (
    <>
      {savedTotal > 0 ? (
        <>
          <p className="todayplay__k">지금까지 연</p>
          <p className="todayplay__big">
            <b data-play-saved>{won(savedTotal)}</b>
            <span className="todayplay__savedtail"> 아꼈어요</span>
          </p>
        </>
      ) : (
        <p className="todayplay__bigtext" data-play-saved-empty>
          해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!
        </p>
      )}
      {cancelRows.length ? (
        <ul className="todayplay__clist">
          {cancelRows.map((r) => {
            const c = canceledMap[r.key];
            return (
              <li key={r.key} className={'todayplay__crow' + (c ? ' is-on' : '')} data-play-crow={r.key}>
                <span className="todayplay__cinfo">
                  <b>{r.name}</b>
                  <i>{c ? `해지 확정 · ${String(c.at || '').slice(0, 10)}` : `월 ${won(r.fee)} · 연 ${won(r.fee * 12)}`}</i>
                </span>
                {c ? (
                  <button type="button" className="todayplay__cbtn todayplay__cbtn--undo" data-play-undo={r.key} onClick={() => onCancel(r.key, r.fee)}>
                    취소
                  </button>
                ) : (
                  <button type="button" className="todayplay__cbtn" data-play-cancel={r.key} onClick={() => onCancel(r.key, r.fee)}>
                    해지했어요
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="todayplay__note">지금 고른 OTT가 없어요 · 위에서 내 OTT를 고르면 여기에 떠요.</p>
      )}
      <hr className="todayplay__rule" />
      <div className="todayplay__weekly" data-play-weekly>
        <p className="todayplay__subk">
          주간 내 기록 리포트 · {weekLabel}
          <span className="todayplay__subc" data-play-mine={report.mineCount}>
            내 찜·시청작 {report.mineCount}편
          </span>
        </p>
        <p className="todayplay__wowline" data-play-wowline={report.count}>
          {report.text}
        </p>
        {report.list.length ? (
          <ul className="todayplay__wowlist">
            {report.list.slice(0, 3).map((x) => (
              <li key={x.id} data-play-wowitem={x.id}>
                <a href={x.url} target="_blank" rel="noopener noreferrer" data-genrank-link="work">
                  <b className={x.dir === 'up' ? 'is-up' : 'is-down'}>
                    {x.dir === 'up' ? '▲' : '▼'} {x.title} {x.delta > 0 ? `+${x.delta}` : x.delta}
                  </b>
                  <em>
                    {x.cat} · {x.rank}위
                  </em>
                </a>
              </li>
            ))}
            {report.list.length > 3 ? <li className="todayplay__wowmore">외 {report.list.length - 3}편</li> : null}
          </ul>
        ) : null}
        <div className="todayplay__streak" data-play-streak={streak.count}>
          {streak.doneThisWeek ? (
            <p className="todayplay__streakb" data-play-streak-done>
              <b><IconFlame size={14} /> {streak.count}주 연속</b>
              <span>이번 주 퀴즈 완료</span>
            </p>
          ) : (
            <a className="todayplay__quizgo" href="#quiz" data-play-quizgo>
              {streak.alive && streak.count > 0 ? <><IconFlame size={14} /> {streak.count}주 연속 · </> : null}이번 주 퀴즈 풀러 가기 →
            </a>
          )}
        </div>
      </div>
    </>
  );

  return (
    <section className="todayplay" id="play" aria-labelledby="playTitle">
      <div className="wrap todayplay__in">
        <div className="todayplay__head">
          <p className="todayplay__eyebrow">
            <span className="todayplay__eyeno">매일 10초</span>3가지 놀이 · 내 기록
          </p>
          <h2 className="todayplay__title" id="playTitle">
            오늘의 놀이 · 내 기록
          </h2>
          <p className="todayplay__lede">설명 0줄 — 톡톡 누르면 내 숫자가 바뀌어요.</p>
          {store.verdict ? (
            <p className={'todayplay__mode todayplay__mode--' + store.verdict} data-play-mode={store.verdict}>
              <span className="todayplay__modebadge">{store.verdict === 'innocent' ? '본전 회수 모드' : '해지 집행 모드'}</span>
              {store.verdict === 'innocent'
                ? '본전 타이머 탭이 열려 있어요 — [봤어요] 1탭으로 편당 단가를 낮추세요.'
                : '누적 절약 탭에서 [해지했어요] 1탭으로 아낀 돈을 쌓으세요.'}
            </p>
          ) : null}
        </div>
        <div className="todayplay__tabs" role="tablist" aria-label="오늘의 놀이 탭" onKeyDown={onTabKey}>
          {TABS.map(tabBtn)}
        </div>
        <div className="todayplay__panel" role="tabpanel" id="playPanel-battle" aria-labelledby="playTab-battle" data-play-panel="battle" hidden={tab !== 'battle'}>
          <div className="todayplay__paper todayplay__paper--battle">{battleBody}</div>
        </div>
        <div className="todayplay__panel" role="tabpanel" id="playPanel-timer" aria-labelledby="playTab-timer" data-play-panel="timer" hidden={tab !== 'timer'}>
          <div className="todayplay__paper todayplay__paper--timer">{timerBody}</div>
        </div>
        <div className="todayplay__panel" role="tabpanel" id="playPanel-savings" aria-labelledby="playTab-savings" data-play-panel="savings" hidden={tab !== 'savings'}>
          <div className="todayplay__paper todayplay__paper--savings">{savingsBody}</div>
        </div>
      </div>
    </section>
  );
}
