import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import AuditApp from './AuditApp.jsx';
import {IconScale, IconClock} from './icons.jsx';
import {
  timeMachine, judgeText, avgLine, defendants, defendantFact, defendantMeta, caseNo,
  gameSeed, gamePlan, parseTmSeed, scoreCard, TM_ROUNDS,
} from './court.js';

/* v18.0 — 제1막 「AI 추천 청문회」 (React 아일랜드).
   scripts/court.py court_html · defendants_html · time_machine_html 과 같은 DOM·같은 문장·같은 숫자.
     ① 호외 마스트헤드 — h1 「AI 추천 청문회」
     ② 피고석 AI 6곳 — 누르면 K-드라마 실측 언급 수(기소 사실)가 펼쳐진다
     ③ 제1호 증거 타임머신 — 3라운드 연도 감각 미니게임(시드로 3편 · ?tmseed=N)
        1라운드 슬라이더(1990~2026) → [연도 판정 확인] 1탭 반전 → [다음 라운드] ×3 → 연도 감각 성적표
        「당신의 평균 연도 vs AI 6곳 1위 평균 2013.6년」 · 「AI는 당신보다 N년 과거에 삽니다」 · 결과 1줄 복사
        [다른 증거 작품]으로 기존 9편 순환 둘러보기 유지(성적표에는 3라운드만 반영)
     ④ 제2~7호 증거 — AI 추천 감사 6장(AuditApp) */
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

export default function CourtApp({ds}) {
  const tm = useMemo(() => timeMachine(ds), [ds]);
  const cs = useMemo(() => caseNo(ds), [ds]);
  const bench = useMemo(() => defendants(ds), [ds]);
  const defaultSeed = useMemo(() => gameSeed(ds), [ds]);
  const [seed, setSeed] = useState(() => {
    try {
      const q = parseTmSeed(window.location.search);
      if (q != null) return q;
    } catch (e) {
      /* ignore */
    }
    return defaultSeed;
  });
  const plan = useMemo(() => gamePlan(tm, seed), [tm, seed]);
  const [r, setR] = useState(0);
  const [guesses, setGuesses] = useState([null, null, null]);
  const [guess, setGuess] = useState(tm.start);
  const [revealed, setRevealed] = useState(false);
  const [browseIdx, setBrowseIdx] = useState(null);
  const [copied, setCopied] = useState(false);
  const copyTimer = useRef(null);
  const [defIdx, setDefIdx] = useState(0);

  useEffect(() => () => clearTimeout(copyTimer.current), []);

  const score = useMemo(() => {
    if (r < TM_ROUNDS) return null;
    const rounds = [];
    for (let i = 0; i < TM_ROUNDS; i++) {
      if (guesses[i] == null) return null;
      rounds.push({index: plan[i], guess: guesses[i]});
    }
    return scoreCard(tm, rounds);
  }, [r, guesses, plan, tm]);
  const finished = !!score;
  const browsing = browseIdx != null;
  const curIdx = browsing ? browseIdx : plan[Math.min(r, TM_ROUNDS - 1)];
  const item = tm.items[curIdx] || tm.items[0];
  const state = finished ? 'score' : revealed ? 'done' : 'idle';

  const onRange = useCallback((e) => {
    setGuess(parseInt(e.target.value, 10));
    setRevealed(false);
  }, []);
  const onGo = useCallback(() => {
    if (revealed) return;
    if (!browsing) {
      setGuesses((prev) => {
        const next = prev.slice();
        next[r] = guess;
        return next;
      });
    }
    setRevealed(true);
  }, [revealed, browsing, r, guess]);
  const onAdvance = useCallback(() => {
    if (browsing) {
      setBrowseIdx(null);
      setGuess(tm.start);
      setRevealed(false);
      return;
    }
    if (r >= TM_ROUNDS - 1) {
      setR(TM_ROUNDS);
      setRevealed(false);
      return;
    }
    setR(r + 1);
    setGuess(tm.start);
    setRevealed(false);
  }, [browsing, r, tm.start]);
  const onNext = useCallback(() => {
    setBrowseIdx((b) => ((b == null ? curIdx : b) + 1) % tm.items.length);
    setGuess(tm.start);
    setRevealed(false);
  }, [curIdx, tm]);
  const resetGame = useCallback((ns) => {
    setSeed(ns);
    setR(0);
    setGuesses([null, null, null]);
    setGuess(tm.start);
    setRevealed(false);
    setBrowseIdx(null);
    setCopied(false);
    try {
      const url = new URL(window.location.href);
      url.searchParams.set('tmseed', String(ns));
      const search = url.searchParams.toString().replace(/%2C/gi, ',');
      window.history.replaceState(null, '', url.pathname + (search ? `?${search}` : '') + url.hash);
    } catch (e) {
      /* ignore */
    }
  }, [tm.start]);
  const onReshuffle = useCallback(() => {
    const ns = Math.floor(Math.random() * 0xffffffff) >>> 0;
    resetGame(ns);
  }, [resetGame]);
  const onAgain = useCallback(() => resetGame(seed), [resetGame, seed]);
  const onCopyScore = useCallback(() => {
    if (!score) return;
    const url = `${window.location.origin}${window.location.pathname}?tmseed=${seed}`;
    copyPlain(`${score.copyLine} — ${url}`, () => {
      setCopied(true);
      clearTimeout(copyTimer.current);
      copyTimer.current = setTimeout(() => setCopied(false), 1500);
    });
  }, [score, seed]);

  const def = bench.list[defIdx] || bench.list[0];
  const advanceLabel = browsing ? '라운드로 돌아가기' : r >= TM_ROUNDS - 1 ? '성적표 보기' : `다음 라운드 (${r + 2}/${TM_ROUNDS})`;

  return (
    <section className="court" id="court" aria-labelledby="h1" data-court>
      <div className="wrap court__in">
        <header className="court__mast">
          <div className="court__edition">
            <span className="court__hooe">호외</span>
            <span className="court__paperline">GenRank AI 추천 청문회 특별호 · AI 6곳의 1위 {tm.top1N}편</span>
            <span className="court__caseno">사건번호 {cs}</span>
          </div>
          <h1 className="court__h1" id="h1">AI 추천 청문회</h1>
          <p className="court__sub">AI 6곳은 2013년에 멈춘 채 당신의 OTT 구독료를 낭비하게 했는가?</p>
        </header>

        <section className="bench" aria-label="피고석 — AI 추천 6곳" data-bench>
          <div className="bench__head">
            <p className="bench__tag">
              <IconScale size={15} />
              피고석
            </p>
            <p className="bench__lede">AI 추천 6곳 — 이름을 누르면 기소 사실이 펼쳐져요.</p>
          </div>
          <div className="bench__row" role="group" aria-label="피고 AI 6곳 — 누르면 기소 사실">
            {bench.list.map((d, i) => (
              <button
                key={d.key}
                type="button"
                className={'bench__btn' + (i === defIdx ? ' is-on' : '')}
                data-bench-btn={d.key}
                aria-pressed={i === defIdx}
                onClick={() => setDefIdx(i)}
              >
                {d.service}
              </button>
            ))}
          </div>
          <div className="bench__panel" role="status" aria-live="polite" data-bench-panel={def.key}>
            <p className="bench__fact" data-bench-fact>
              {defendantFact(def)}
            </p>
            <p className="bench__meta">
              <span>{defendantMeta(def)}</span>
              <span className="bench__sep" aria-hidden="true">·</span>
              <a className="bench__src" href={def.url} target="_blank" rel="noopener noreferrer" data-bench-link>
                GenRank 원문 <span aria-hidden="true">↗</span>
              </a>
            </p>
          </div>
        </section>

        <section
          className="tm"
          aria-labelledby="tmTitle"
          data-tm
          data-tm-state={state}
          data-tm-index={item.index}
          data-tm-round={Math.min(r + 1, TM_ROUNDS)}
          data-tm-total={TM_ROUNDS}
          data-tm-seed={seed}
          data-tm-browsing={browsing ? '1' : '0'}
        >
          <header className="tm__head">
            <p className="tm__tag">
              <IconClock size={15} />
              <span className="tm__no">제1호 증거</span>
              타임머신 — 이 작품, 몇 년도 작품일까요?
            </p>
            <p className="tm__count">
              <span data-tm-roundlabel>라운드 <b>{Math.min(r + 1, TM_ROUNDS)}</b>/{TM_ROUNDS}</span>
            </p>
          </header>
          <div className="tm__body" hidden={finished}>
            <figure className="tm__poster">
              {item.poster ? (
                <img src={item.poster} alt={`「${item.title}」 포스터`} width="500" height="750" loading="eager" decoding="async" />
              ) : null}
            </figure>
            <div className="tm__main">
              <p className="tm__cat">
                {item.category} 1위 · AI 1위 {tm.top1N}편 중 {item.index + 1}번째
              </p>
              <h2 className="tm__title" id="tmTitle">
                {item.title}
              </h2>
              <div className="tm__guess">
                <label className="tm__lab" htmlFor="tmYear">
                  당신의 예상 연도 <b className="tm__year" data-tm-year>{guess}년</b>
                </label>
                <input
                  className="tm__range"
                  id="tmYear"
                  type="range"
                  min={tm.min}
                  max={tm.max}
                  step="1"
                  value={guess}
                  aria-valuetext={`${guess}년`}
                  data-tm-range
                  onChange={onRange}
                />
                <div className="tm__scale" aria-hidden="true">
                  <span>{tm.min}</span>
                  <span>2000</span>
                  <span>2010</span>
                  <span>2020</span>
                  <span>{tm.max}</span>
                </div>
              </div>
              <div className="tm__acts">
                <button type="button" className="tm__go" data-tm-go onClick={onGo}>
                  연도 판정 확인
                </button>
                <button type="button" className="tm__next" data-tm-next onClick={onNext}>
                  다른 증거 작품
                </button>
              </div>
              <div className="tm__reveal" data-tm-reveal role="status" aria-live="polite" hidden={!revealed}>
                <p className="tm__verdict" data-tm-verdict>
                  {judgeText(item, guess)}
                </p>
                <p className="tm__stat" data-tm-stat>
                  {avgLine(tm)}
                </p>
                {browsing ? <p className="tm__browsing" data-tm-browse-note>둘러보기 — 성적표에는 3라운드만 반영돼요.</p> : null}
                <button type="button" className="tm__advance" data-tm-advance onClick={onAdvance}>
                  {advanceLabel}
                </button>
              </div>
              <p className="tm__src">
                <a href={item.genrankUrl} target="_blank" rel="noopener noreferrer" data-tm-link>
                  「{item.title}」 GenRank 원문 <span aria-hidden="true">↗</span>
                </a>
              </p>
            </div>
          </div>
          <div className="tm__score" data-tm-score hidden={!finished}>
            {score ? (
              <>
                <p className="tm__scorek">3라운드 성적표 · 연도 감각</p>
                <p className="tm__scoreline" data-tm-score-line>{score.line}</p>
                <p className="tm__scorecmp" data-tm-score-cmp>{score.compareText}</p>
                <p className="tm__scoreexact" data-tm-score-exact>
                  정확히 맞힌 편 {score.exact}/{score.n} · AI 1위 {tm.top1N}편 평균 {score.aiAvgText}년작({score.avgAgeText}년 전)
                </p>
                <ol className="tm__scorerows" data-tm-score-rows>
                  {score.rows.map((row, i) => (
                    <li key={i} className="tm__scorerow" data-tm-score-row data-exact={row.exact ? '1' : '0'}>
                      <span className="tm__scorerowt">{row.title}</span>
                      <b className="tm__scorerowv tabular">
                        예상 {row.guess}년 → 실제 {row.year}년 ({row.diff > 0 ? '+' : ''}{row.diff}년{row.exact ? ' · 정확' : ''})
                      </b>
                    </li>
                  ))}
                </ol>
                <div className="tm__scoreacts">
                  <button type="button" className="tm__go" data-tm-score-copy onClick={onCopyScore}>
                    {copied ? '복사했어요' : '결과 1줄 복사'}
                  </button>
                  <button type="button" className="tm__next" data-tm-reshuffle onClick={onReshuffle}>
                    3편 다시 뽑기
                  </button>
                  <button type="button" className="tm__next" data-tm-again onClick={onAgain}>
                    같은 3편 다시 하기
                  </button>
                </div>
              </>
            ) : (
              <>
                <p className="tm__scorek">3라운드 성적표 · 연도 감각</p>
                <p className="tm__scoreline" data-tm-score-line>당신의 평균 연도: — vs AI 6곳 1위 평균: {tm.avgYearText}년</p>
                <p className="tm__scorecmp" data-tm-score-cmp />
                <p className="tm__scoreexact" data-tm-score-exact />
                <ol className="tm__scorerows" data-tm-score-rows />
                <div className="tm__scoreacts">
                  <button type="button" className="tm__go" data-tm-score-copy>
                    결과 1줄 복사
                  </button>
                  <button type="button" className="tm__next" data-tm-reshuffle>
                    3편 다시 뽑기
                  </button>
                  <button type="button" className="tm__next" data-tm-again>
                    같은 3편 다시 하기
                  </button>
                </div>
              </>
            )}
          </div>
        </section>

        <AuditApp ds={ds} />
      </div>
    </section>
  );
}
