import React, {useMemo, useState} from 'react';
import {computeInsights} from './logic.js';
import {OttMark} from './Logos.jsx';

/* ── v9 「AI 사각지대 진단」 (OTT 편향 지수 · 시간 왜곡 · 표심 격차) ─────────
   scripts/build_site.py 의 insights_explorer_ssr() 와 같은 DOM·같은 숫자를 다시 그린다.
   숫자는 전부 dataset.json 에서 computeInsights() 로 계산한다. */
const pct = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));

function Tabs({tab, setTab}) {
  const defs = [
    ['bias', 'OTT 편향 지수'],
    ['time', '시간 왜곡'],
    ['gap', '표심 격차'],
  ];
  return (
    <div className="ins-tabs switch" role="tablist" aria-label="사각지대 진단 탭">
      {defs.map(([k, label]) => (
        <button
          key={k}
          type="button"
          className={'seg seg--square ins-tab' + (tab === k ? ' is-on' : '')}
          role="tab"
          id={`insTab-${k}`}
          aria-controls={`insPanel-${k}`}
          aria-selected={tab === k}
          tabIndex={tab === k ? 0 : -1}
          data-ins-tab={k}
          onClick={() => setTab(k)}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

function BiasPanel({b, s}) {
  return (
    <div className="ins-panel" id="insPanel-bias" role="tabpanel" aria-labelledby="insTab-bias" data-ins-panel="bias" hidden={false}>
      <div className="ins-panelhead">
        <h3 className="ins-h">AI 6곳이 꼽은 K-드라마는 어느 OTT에 몰려 있나</h3>
        <p className="ins-lead">
          티빙 언급 비중 <b>{b.tvingHi.service} {pct(b.tvingHi.pct)}%</b> vs <b>{b.tvingLo.service} {pct(b.tvingLo.pct)}%</b>. 같은 K-드라마를 물어도 AI마다 꼽는 작품이 달라, 그 작품이 있는 OTT도 달라져요.
        </p>
      </div>
      <div className="tablewrap">
        <table className="bias">
          <caption className="sr-only">AI 6곳의 OTT별 언급 가중 비중 — 칸마다 비율과 분수</caption>
          <thead>
            <tr>
              <th scope="col">AI</th>
              {b.cols.map((c) => (
                <th scope="col" key={c.key}>{c.name}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {b.rows.map((r) => (
              <tr key={r.key} data-bias-row={r.key} data-den={r.den}>
                <th scope="row">
                  {r.service}
                  <small>{r.model}</small>
                </th>
                {r.cells.map((cell) => (
                  <td key={cell.key} data-ott={cell.key} data-n={cell.n} data-den={r.den} data-pct={cell.pct.toFixed(1)}>
                    <span className="bias__track" aria-hidden="true">
                      <i style={{width: `${cell.pct.toFixed(1)}%`}} />
                    </span>
                    <b>{pct(cell.pct)}%</b>
                    <small>{cell.n}/{r.den}</small>
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="ins-note">
        분모 = K-드라마 상위 10편 중 국내 OTT 정보가 확인된 {b.mappedCount}편({b.mappedTitles.join(' · ')})에 대한 그 AI의 언급 수 합계. 5편 모두 넷플릭스 작품이라 넷플릭스는 6곳 모두 {pct(b.netflixPct)}%, {b.zeroNote}은 6곳 모두 0%예요.{' '}
        <a className="srclink" href={b.catUrl} target="_blank" rel="noopener noreferrer" data-genrank-link="insight">근거: GenRank {b.catLabel} 원문 ↗</a>
      </p>
      <h4 className="ins-h4">44편 전체 OTT 공급 — 어디에 몰려 있나</h4>
      <ul className="supbars">
        {s.perOtt
          .slice()
          .sort((x, y) => y.n - x.n)
          .map((o) => (
            <li key={o.key} data-sup-ott={o.key} data-n={o.n} data-pct={o.pct.toFixed(1)}>
              <span className="supbars__k">
                <OttMark k={o.key} size={14} className="supbars__logo" />
                {o.name}
              </span>
              <span className="supbars__track" aria-hidden="true">
                <i style={{width: `${o.pct.toFixed(1)}%`}} />
              </span>
              <b className="tabular">{o.n}/{s.total}</b>
              <em className="tabular">{pct(o.pct)}%</em>
            </li>
          ))}
      </ul>
      <p className="ins-fact">
        <b>한 곳에서만 볼 수 있는 작품 {s.exclusive}편</b>(OTT 있는 {s.withOtt}편의 {pct(s.exclusivePct)}%) — 그중 <b>{s.exclusiveNetflix}편({pct(s.exclusiveNetflixPct)}%)이 넷플릭스 독점</b>. 국내 OTT도 유튜브도 없는 작품은 {s.noOttNoYt}편({s.noOttNoYtNames.join(' · ')}).
      </p>
    </div>
  );
}

function TimePanel({t}) {
  const old = t.oldest;
  const nw = t.newest;
  return (
    <div className="ins-panel" id="insPanel-time" role="tabpanel" aria-labelledby="insTab-time" data-ins-panel="time">
      <div className="ins-panelhead">
        <h3 className="ins-h">AI는 새 작품보다 옛 명작부터 꼽는다</h3>
        <p className="ins-lead">
          44편 평균 <b>{t.avgAgeAll.toFixed(1)}년</b> 된 작품 · 이번 주 1위 9편은 평균 <b>{t.avgAgeTop1.toFixed(1)}년</b>. 가장 오래된 분야는 <b>{old.label} {old.avgAge.toFixed(1)}년</b>, 가장 최근은 <b>{nw.label} {nw.avgAge.toFixed(1)}년</b>이에요.
        </p>
      </div>
      <ul className="tbars" aria-label="방영 연도 _ 4구간">
        {t.buckets.map((bk) => (
          <li key={bk.key} data-bucket={bk.key} data-n={bk.n} data-pct={bk.pct.toFixed(1)}>
            <span className="tbars__k">{bk.label}</span>
            <span className="tbars__track" aria-hidden="true">
              <i style={{width: `${bk.pct.toFixed(1)}%`}} />
            </span>
            <b className="tabular">{bk.n}편</b>
            <em className="tabular">{pct(bk.pct)}%</em>
          </li>
        ))}
      </ul>
      <p className="ins-note">
        연도를 확인한 {t.yearKnown}편 기준({t.missingYear}편은 연도 정보 없음: {t.missingYearNames.join(' · ')}). 1위 {t.top1N}편은 {t.top1Buckets.map((x) => `${x.label} ${x.n}편`).join(', ')}.
      </p>
      <div className="ageduo">
        <a className="agecard" href={old.url} target="_blank" rel="noopener noreferrer" data-genrank-link="insight">
          <span className="agecard__k">가장 오래된 분야</span>
          <b className="agecard__v">{old.label} {old.avgAge.toFixed(1)}년</b>
          <span className="agecard__d">1~5위 평균 {old.avgYear.toFixed(1)}년작 · GenRank 원문 ↗</span>
        </a>
        <a className="agecard" href={nw.url} target="_blank" rel="noopener noreferrer" data-genrank-link="insight">
          <span className="agecard__k">가장 최근 분야</span>
          <b className="agecard__v">{nw.label} {nw.avgAge.toFixed(1)}년</b>
          <span className="agecard__d">1~5위 평균 {nw.avgYear.toFixed(1)}년작 · GenRank 원문 ↗</span>
        </a>
      </div>
    </div>
  );
}

function GapPanel({g}) {
  const ms = g.mostSplit;
  const mx = g.maxSingle;
  const zm = g.zeroModel;
  const ov = g.overindex;
  const sg = g.surge;
  return (
    <div className="ins-panel" id="insPanel-gap" role="tabpanel" aria-labelledby="insTab-gap" data-ins-panel="gap">
      <div className="ins-panelhead">
        <h3 className="ins-h">같은 K-드라마 10편, AI 6곳의 표심은 어디서 갈리나</h3>
        <p className="ins-lead">
          6곳 모두가 언급한 작품은 {g.worksN}편 중 <b>{g.unanimous}편</b>. 가장 갈린 작품은 <b>「{ms.work}」</b> — {ms.hiService} <b>{ms.hi}회</b> vs {ms.loService} <b>{ms.lo}회</b>.
        </p>
      </div>
      <ul className="facts-list">
        <li data-fact="unanimous"><b>{g.unanimous}/{g.worksN}편 만장일치</b> — AI 6곳 모두가 답변에서 언급한 K-드라마</li>
        <li data-fact="split"><b>「{ms.work}」</b> {ms.hiService} {ms.hi}회 · {ms.loService} {ms.lo}회 — 가장 많이 갈린 작품 (격차 {ms.spread})</li>
        <li data-fact="single"><b>{mx.service} → 「{mx.work}」 {mx.count}회</b> — 답변 {mx.answers}개 중 {mx.count}개({pct(mx.pctOfAnswers)}%), {mx.service} 전체 언급 {mx.serviceTotal}회의 {pct(mx.pctOfService)}%</li>
        <li data-fact="zero"><b>{zm.service}</b>은 {g.worksN}편 중 {zm.zeros}편({zm.names.join(' · ')})을 한 번도 꼽지 않았어요</li>
        <li data-fact="over"><b>{ov.service} → 「{ov.work}」</b> — 이 AI 언급의 {pct(ov.sharePct)}% (전체 평균 {pct(ov.overallPct)}%의 {ov.index.toFixed(1)}배)</li>
        <li data-fact="surge"><b>「{sg.title}」</b> 지난주 {sg.prev}위 → 이번 주 {sg.rank}위 (+{sg.gain}계단) · {sg.catLabel}</li>
      </ul>
      <p className="ins-note">
        K-드라마 상위 10편 × AI 6곳 언급 횟수(답변 32개 기준)에서 계산.{' '}
        <a className="srclink" href={g.catUrl} target="_blank" rel="noopener noreferrer" data-genrank-link="insight">근거: GenRank {g.catLabel} 원문 ↗</a> ·{' '}
        <a className="srclink" href={sg.url} target="_blank" rel="noopener noreferrer" data-genrank-link="insight">GenRank 「{sg.title}」 원문 ↗</a>
      </p>
    </div>
  );
}

export default function InsightsApp({ds}) {
  const ins = useMemo(() => computeInsights(ds), [ds]);
  const [tab, setTab] = useState('bias');
  const b = ins.bias;
  const t = ins.time;
  const g = ins.gap;
  const s = ins.supply;
  return (
    <>
      <Tabs tab={tab} setTab={setTab} />
      <div className="ins-panels">
        {tab === 'bias' ? <BiasPanel b={b} s={s} /> : null}
        {tab === 'time' ? <TimePanel t={t} /> : null}
        {tab === 'gap' ? <GapPanel g={g} /> : null}
      </div>
      <div className="ins-cats">
        <span className="ins-cats__k">분야별 GenRank 원문</span>
        <ul className="catlinks">
          {ins.categories.map((c) => (
            <li key={c.key}>
              <a href={c.url} target="_blank" rel="noopener noreferrer" data-genrank-link="category">{c.label} ↗</a>
            </li>
          ))}
        </ul>
      </div>
    </>
  );
}
