import React, {useMemo} from 'react';
import PRICING from './ott_pricing.json';
import {computeFindings} from './findings.js';

/* v16.1 — 핵심 줄의 숫자 토큰을 굵게(scripts/findings.py emph 와 같은 정규식). 텍스트는 그대로 innerText 에 남는다. */
const NUM_RE = /(\d[\d,]*(?:\.\d+)?%?)/g;
/* v17 — 제1막 「AI 추천 청문회」 기소 증거 번호: 제1호는 타임머신, 이 4장은 제2~5호 증거 (scripts/findings.py EVIDENCE_NO 와 같은 값). */
const EVIDENCE_NO = {time: '증거 2호', split: '증거 3호', access: '증거 4호', fossil: '증거 5호', consensus: '증거 6호', newcost: '증거 7호'};
function emph(text) {
  return String(text).split(NUM_RE).map((part, i) => (i % 2 === 1 ? <b key={i} className="acard__num">{part}</b> : part));
}

/* v16 — 첫 화면 영수증 바로 아래 「AI 추천 감사」 4장 (React 아일랜드).
   scripts/findings.py compute_findings + findings_html 과 같은 수치·같은 DOM·같은 문장.
   각 카드 옆에 실제 GenRank.com 원문 딥링크(작품·분야·질문 · HTTP 200 확인 주소)를 붙인다. */
export default function AuditApp({ds}) {
  const fd = useMemo(() => computeFindings(ds, PRICING), [ds]);
  return (
    <section className="audit" id="audit" aria-labelledby="auditTitle" data-audit>
      <div className="wrap audit__in">
        <div className="audit__head">
          <p className="audit__eyebrow"><span className="audit__no">제2~7호 증거</span>AI 추천 감사 · 데이터가 드러낸 6가지 · <span className="nw">요금 계산 너머</span></p>
          <h2 className="audit__title" id="auditTitle">AI가 “1위”라고 추천한 {fd.top1N}편 — 몇{' '}년{' '}전 작품이고, AI끼리 얼마나 갈리나</h2>
          <p className="audit__lede">
            내 OTT 7곳 · 제작연도 · 모델별 언급 수를 GenRank.com 원문({fd.week} · AI 6곳)과 대조해 감사했어요. 영수증의 모든 숫자 옆에 원문 딥링크(작품·분야·질문)를 붙였어요.
          </p>
        </div>
        <div className="audit__grid" data-audit-grid>
          {fd.list.map((f) => (
            <article key={f.key} className="acard" data-finding={f.key}>
              <p className="acard__top"><span className="acard__no">{EVIDENCE_NO[f.key] || f.no}</span><span className="acard__k">{f.kicker}</span></p>
              <p className="acard__big"><b>{f.big}</b><span>{f.bigk}</span></p>
              <h3 className="acard__t">{f.title}</h3>
              <p className="acard__d">
                {f.points.map((pt, i) => (
                  <span key={i} className="acard__pt">{emph(pt)}</span>
                ))}
              </p>
              <ul className="acard__facts">
                {f.facts.map((x, i) => (
                  <li key={i}><b>{x.v}</b><span>{x.k}</span></li>
                ))}
              </ul>
              <p className="acard__src">
                <span className="acard__srck">근거 원문</span>
                {f.links.map((l, i) => (
                  <React.Fragment key={i}>
                    {i > 0 ? <span className="acard__sep" aria-hidden="true"> · </span> : null}
                    <span className="acard__srci">
                      <a className="acard__link" href={l.url} target="_blank" rel="noopener noreferrer" data-genrank-link={l.kind}>
                        {l.label} <span aria-hidden="true">↗</span>
                      </a>
                    </span>
                  </React.Fragment>
                ))}
              </p>
            </article>
          ))}
        </div>
        <p className="audit__method">{fd.method}</p>
      </div>
    </section>
  );
}
