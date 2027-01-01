import React, {useMemo, useState} from 'react';
import AuditApp from './AuditApp.jsx';
import {IconScale, IconClock} from './icons.jsx';
import {timeMachine, judgeText, avgLine, defendants, defendantFact, defendantMeta, caseNo} from './court.js';

/* v17 — 제1막 「AI 추천 청문회」 (React 아일랜드).
   scripts/court.py court_html · defendants_html 과 같은 DOM·같은 문장·같은 숫자.
     ① 호외 마스트헤드 — h1 「AI 추천 청문회」
     ② 피고석 AI 6곳 — 누르면 K-드라마 실측 언급 수(기소 사실)가 펼쳐진다
     ③ 제1호 증거 타임머신 — 포스터+제목만 보고 연도 슬라이더(1990~2026) → [연도 판정 확인] 1탭 반전
     ④ 제2~5호 증거 — 기존 AI 추천 감사 4장(AuditApp) 그대로 */
export default function CourtApp({ds}) {
  const tm = useMemo(() => timeMachine(ds), [ds]);
  const cs = useMemo(() => caseNo(ds), [ds]);
  const bench = useMemo(() => defendants(ds), [ds]);
  const [idx, setIdx] = useState(tm.oldestIndex);
  const [guess, setGuess] = useState(tm.start);
  const [revealed, setRevealed] = useState(false);
  const [defIdx, setDefIdx] = useState(0);

  const item = tm.items[idx] || tm.items[0];
  const def = bench.list[defIdx] || bench.list[0];
  const state = revealed ? 'done' : 'idle';

  function onRange(e) {
    setGuess(parseInt(e.target.value, 10));
    setRevealed(false);
  }
  function onGo() {
    setRevealed(true);
  }
  function onNext() {
    setIdx((i) => (i + 1) % tm.items.length);
    setGuess(tm.start);
    setRevealed(false);
  }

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

        <section className="tm" aria-labelledby="tmTitle" data-tm data-tm-state={state} data-tm-index={item.index}>
          <header className="tm__head">
            <p className="tm__tag">
              <IconClock size={15} />
              <span className="tm__no">제1호 증거</span>
              타임머신 — 이 작품, 몇 년도 작품일까요?
            </p>
            <p className="tm__count">
              <b data-tm-count>{item.index + 1}</b>/{tm.top1N}
            </p>
          </header>
          <div className="tm__body">
            <figure className="tm__poster">
              {item.poster ? (
                <img src={item.poster} alt={`「${item.title}」 포스터`} width="500" height="750" loading="eager" decoding="async" />
              ) : null}
            </figure>
            <div className="tm__main">
              <p className="tm__cat">{item.category} 1위</p>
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
              </div>
              <p className="tm__src">
                <a href={item.genrankUrl} target="_blank" rel="noopener noreferrer" data-tm-link>
                  「{item.title}」 GenRank 원문 <span aria-hidden="true">↗</span>
                </a>
              </p>
            </div>
          </div>
        </section>

        <AuditApp ds={ds} />
      </div>
    </section>
  );
}
