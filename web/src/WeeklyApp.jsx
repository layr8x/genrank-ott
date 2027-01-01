import React, {useMemo, useState} from 'react';
import {computeViral} from './viral.js';
import PRICING from './ott_pricing.json';
import {markQuizDoneInStorage, PLAY_EVENT} from './play.js';

/* ── v13 주간 탭 — AI 반전 퀴즈 3문항 · 이번 주 한눈에 · 주간 순위 급변(WoW)
   부록 「주간 변동·반전 퀴즈」 탭의 React 아일랜드. scripts/build_site.py weekly_ssr() 와 같은 DOM. */
/* ── v12 — AI 반전 퀴즈 (1탭 뒤집기 · 3문항 탭 전환) ─────────────────────── */
function Quiz({items, weekStart}) {
  const [idx, setIdx] = useState(0);
  const [revealed, setRevealed] = useState(false);
  /* v15 — 이번 주 퀴즈 3문항을 모두 「답 보기」 하면 gr-ott:savings_v1.quizStreak +1 (🔥 N주 연속) */
  const [seen, setSeen] = useState(() => []);
  const q = items[idx] || items[0];
  const reveal = () => {
    setRevealed(true);
    if (q && seen.indexOf(q.key) < 0) {
      const ns = [...seen, q.key];
      setSeen(ns);
      if (items.length > 0 && items.every((it) => ns.indexOf(it.key) >= 0)) {
        markQuizDoneInStorage(weekStart);
        try {
          window.dispatchEvent(new Event(PLAY_EVENT));
        } catch (e) {
          /* ignore */
        }
      }
    }
  };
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
            <button type="button" className="quiz__btn quiz__btn--reveal" data-quiz-reveal onClick={reveal}>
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
  /* v13.3 — TOP3 밖 변동작까지 담는 「전체 변동 목록」 행 (scripts/build_site.py wow_ssr allrow 와 같은 DOM) */
  const allrow = (x, kind) => {
    const up = kind === 'up';
    return (
      <li
        key={`all-${kind}-${x.id}`}
        className={'wow__allrow wow__allrow--' + kind}
        data-wow-all-row
        data-dir={kind}
        data-work={x.id}
        data-prev={x.prev}
        data-rank={x.rank}
        data-delta={x.delta}
      >
        <a className="wow__alllink" href={`w/${x.id}/index.html`}>
          <span className="wow__allpos tabular">
            <b>{x.rank}</b>
            <small>위</small>
          </span>
          <span className="wow__allinfo">
            <b className="wow__allname">「{x.title}」</b>
            <small className="wow__allcat">{x.cat} · 지난주 {x.prev}위</small>
          </span>
          <span className={'wow__alldelta wow__alldelta--' + kind}>
            <b>{up ? '▲' : '▼'} {Math.abs(x.delta)}</b>
            <small>계단</small>
          </span>
        </a>
      </li>
    );
  };
  const allUps = wow.all_ups || [];
  const allDowns = wow.all_downs || [];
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
          <details className="wow__all" data-wow-all>
            <summary className="wow__all-sum">
              <span className="wow__all-k">전체 변동 목록</span>
              <span className="wow__all-v">
                상승 {allUps.length}편 · 하락 {allDowns.length}편 — TOP3 밖 변동작까지 전부
              </span>
              <b className="wow__all-c tabular">{allUps.length + allDowns.length}편</b>
              <svg className="wow__all-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                <path d="M4 6l4 4 4-4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </summary>
            <div className="wow__all-cols">
              <div className="wow__all-col">
                <p className="wow__colk">상승 전체 {allUps.length}편</p>
                <ol className="wow__all-list" data-wow-all-list="up">
                  {allUps.map((x) => allrow(x, 'up'))}
                </ol>
              </div>
              <div className="wow__all-col">
                <p className="wow__colk">하락 전체 {allDowns.length}편</p>
                <ol className="wow__all-list" data-wow-all-list="down">
                  {allDowns.map((x) => allrow(x, 'down'))}
                </ol>
              </div>
            </div>
          </details>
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

export default function WeeklyApp({ds}) {
  const viral = useMemo(() => computeViral(ds), [ds]);
  return (
    <>
      <div className="wrap wk__top">
        <p className="eyebrow wk__eyebrow">
          <span className="eyebrow__no">03</span>주간 변동 · AI 반전 퀴즈
        </p>
        <Quiz items={viral.quiz} weekStart={ds.meta.week_start || ''} />
        <WeekSummary s={viral.week_summary} checkedAt={PRICING.checked_at} />
      </div>
      <WowBoard wow={viral.wow} />
    </>
  );
}
