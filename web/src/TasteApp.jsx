import React, {useMemo, useState} from 'react';
import {Table, proportional, pixel} from '@astryxdesign/core/Table';
import {TabList, Tab} from '@astryxdesign/core/TabList';
import {SegmentedControl, SegmentedControlItem} from '@astryxdesign/core/SegmentedControl';
import {heatLead, qUrl} from './logic.js';

// v6.3 — 히트맵 컬럼 헤더는 한글 1줄 간결명만. 풀네임·영문 모델명은 title/aria-label 에만 둔다.
const SHORT = {chatgpt: 'ChatGPT', naver_briefing: '네이버 브리핑', claude: 'Claude', gemini: 'Gemini', google_aio: '구글 개요', naver_tab: '네이버 AI탭'};
const MODEL_SHORT = {gemini: 'Gemini', claude: 'Claude', chatgpt: 'ChatGPT'};

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
}

/* ── AI 6곳 표심 (Astryx Table) — v6.3 정보 다이어트 ───────── */
function Heat({cat, panel}) {
  const mm = cat.model_mentions;
  const order = mm.order;
  const maxc = useMemo(() => Math.max(...mm.rows.map((r) => Math.max(...r.counts))), [mm]);
  const b1 = Math.max(1, Math.floor(maxc * 0.25));
  const b2 = Math.max(b1 + 1, Math.floor(maxc * 0.5));
  const b3 = Math.max(b2 + 1, Math.floor(maxc * 0.75));
  const lvl = (c) => (c === 0 ? 0 : c <= b1 ? 1 : c <= b2 ? 2 : c <= b3 ? 3 : 4);
  const [sortMode, setSortMode] = useState('rank');
  const [sel, setSel] = useState(null);

  const names = order.map((k) => panel[k].service);
  const lead = useMemo(() => heatLead(cat, panel), [cat, panel]);
  const ansN = useMemo(() => {
    const m = String(mm.unit || '').match(/답변\s*(\d+)개/);
    return m ? m[1] : '';
  }, [mm.unit]);
  const legendLine = ansN ? `답변 ${ansN}개 중 언급 횟수 · 칸을 누르면 자세히` : `언급 횟수 · 칸을 누르면 자세히`;
  const capSmall = `${cat.label} 상위 ${mm.rows.length}편${ansN ? ` · 답변 ${ansN}개` : ''}`;

  const rows = useMemo(() => {
    const arr = mm.rows.map((r, idx) => ({
      id: idx,
      name: r.name,
      counts: r.counts,
      mentioned: r.counts.filter((c) => c > 0).length,
      zero: r.counts.filter((c) => c === 0).length,
      spread: Math.max(...r.counts) - Math.min(...r.counts),
    }));
    if (sortMode === 'split') arr.sort((a, b) => b.zero - a.zero || b.spread - a.spread || a.id - b.id);
    return arr;
  }, [mm, sortMode]);

  const toggleCol = (i) => setSel((cur) => (cur && cur.type === 'col' && cur.idx === i ? null : {type: 'col', idx: i}));
  const toggleRow = (idx) => setSel((cur) => (cur && cur.type === 'row' && cur.idx === idx ? null : {type: 'row', idx}));

  const detail = useMemo(() => {
    if (!sel) return <>{legendLine}</>;
    if (sel.type === 'col') {
      const i = sel.idx;
      let total = 0,
        top = '',
        topc = -1;
      const zeros = [];
      mm.rows.forEach((r) => {
        const c = r.counts[i];
        total += c;
        if (c > topc) {
          topc = c;
          top = r.name;
        }
        if (c === 0) zeros.push(r.name);
      });
      return (
        <>
          <b>{names[i]}</b> — 합쳐 {total}회{zeros.length ? ` · 0회 ${zeros.length}편(${zeros.join(' · ')})` : ` · ${mm.rows.length}편 모두 언급`} · 최다 「{top}」 {topc}회
        </>
      );
    }
    const r = mm.rows[sel.idx];
    if (!r) return null;
    let max = -1,
      min = 999,
      mentioned = 0;
    const maxN = [],
      minN = [];
    r.counts.forEach((c, ci) => {
      if (c > 0) mentioned++;
      if (c > max) {
        max = c;
        maxN.length = 0;
        maxN.push(names[ci]);
      } else if (c === max) maxN.push(names[ci]);
      if (c < min) {
        min = c;
        minN.length = 0;
        minN.push(names[ci]);
      } else if (c === min) minN.push(names[ci]);
    });
    return (
      <>
        <b>「{r.name}」</b> — {r.counts.length}곳 중 {mentioned}곳 언급 · 최다 {maxN.join(' · ')} {max}회 ·{' '}
        {min === 0 ? '0회 ' : '최저 '}
        {minN.join(' · ')} {min}회
      </>
    );
  }, [sel, mm, names, legendLine]);

  const columns = useMemo(() => {
    const cols = [
      {
        key: 'name',
        header: <span className="heat__corner">작품</span>,
        width: proportional(1.5, {minWidth: 160}),
        renderCell: (r) => (
          <button
            type="button"
            className={'heat__row' + (sel && sel.type === 'row' && sel.idx === r.id ? ' is-on' : '')}
            data-heat-row={r.id}
            aria-pressed={!!(sel && sel.type === 'row' && sel.idx === r.id)}
            onClick={() => toggleRow(r.id)}
          >
            {r.name}
          </button>
        ),
      },
    ];
    order.forEach((k, i) => {
      const p = panel[k];
      const name = SHORT[k] || p.service;
      cols.push({
        key: 'c' + i,
        header: (
          <button
            type="button"
            className={'heat__col' + (sel && sel.type === 'col' && sel.idx === i ? ' is-on' : '')}
            data-heat-col={i}
            data-name={p.service}
            title={`${p.service} · ${p.model}`}
            aria-label={`${p.service} (${p.model})`}
            aria-pressed={!!(sel && sel.type === 'col' && sel.idx === i)}
            onClick={() => toggleCol(i)}
          >
            <span className="heat__short">{name}</span>
          </button>
        ),
        width: proportional(1, {minWidth: 58}),
        align: 'center',
        renderCell: (r) => {
          const v = r.counts[i];
          const lv = lvl(v);
          const cls =
            'heat__cell h' + lv +
            (v === 0 ? ' is-zero' : '') +
            (sel && sel.type === 'col' && sel.idx === i ? ' col-hi' : '') +
            (sel && sel.type === 'row' && sel.idx === r.id ? ' row-hi' : '');
          /* v6.4 — 0회 칸은 숫자 대신 옅은 줄표만 두고, 접근성 라벨은 「0회」 */
          if (v === 0) {
            return (
              <span className={cls}>
                <span aria-hidden="true">—</span>
                <span className="sr-only">0회</span>
              </span>
            );
          }
          return <span className={cls}>{v}</span>;
        },
      });
    });
    cols.push({
      key: 'agree',
      header: <span className="heat__agreeh">언급</span>,
      width: pixel(84),
      align: 'end',
      renderCell: (r) => (
        <span className="agree__m">
          <b>{r.mentioned}</b>/{r.counts.length}
        </span>
      ),
    });
    return cols;
  }, [mm, order, panel, names, sel, lvl]);

  return (
    <div className="heat" data-heat>
      <div className="heat__cap blocktitle" title={`${mm.window} 답변 기준`}>
        AI 6곳이 이 작품을 이야기한 횟수
        <small>{capSmall}</small>
      </div>
      <div className="heat__bar">
        <div className="heat__legend" aria-label="색 범례">
          <span className="heat__lg"><i className="h0" />0회</span>
          <span className="heat__lg"><i className="h1" />1–{b1}</span>
          <span className="heat__lg"><i className="h2" />{b1 + 1}–{b2}</span>
          <span className="heat__lg"><i className="h3" />{b2 + 1}–{b3}</span>
          <span className="heat__lg"><i className="h4" />{b3 + 1}–{maxc}</span>
        </div>
        <SegmentedControl label="정렬" value={sortMode} onChange={setSortMode} size="sm">
          <SegmentedControlItem value="rank" label="순위대로" />
          <SegmentedControlItem value="split" label="의견이 갈린 순" />
        </SegmentedControl>
      </div>
      <p className="heat__lead" id="heatLead">{lead}</p>
      <div className="tablewrap heat__table">
        <Table data={rows} columns={columns} idKey="id" density="compact" dividers="rows" hasHover />
      </div>
      <p className="heat__detail" id="heatDetail" aria-live="polite">
        {detail}
      </p>
    </div>
  );
}

function sum(a) {
  return a.reduce((x, y) => x + y, 0);
}

/* ── 질문 보드 (Astryx TabList) ────────────────────────────
   v7.2 — 질문 숫자 2종 미니 바(랭킹 점수 · 답변에 나온 작품) + 1·2·3위 행마다
   순위 칩 · 매칭되는 포스터 썸네일 · 상대 막대 · 종합 점수(실제 dataset 수치만). */
const PODIUM_BAR = [100, 67, 33];

function Questions({cat, overall, worksByTitle}) {
  const qs = cat.questions || [];
  const key = cat.key;
  const [val, setVal] = useState('1');
  if (!qs.length) return null;
  const distinct = new Set(qs.map((q) => q.top3[0][0])).size;
  const t1Count = qs.filter((q) => q.top3[0][0] === overall).length;
  const maxBrands = Math.max(...qs.map((q) => q.brands || 0), 1);
  const workScore = (w) => {
    if (!w) return null;
    const ap = (w.appearances || []).find((a) => a.category === key) || (w.appearances || [])[0];
    return ap ? ap.score : null;
  };
  return (
    <div className="qboard" data-qboard>
      <h3 className="blocktitle">
        질문 {qs.length}개, 1위는 {distinct}번 바뀌었어요
        <small>같은 AI 6곳도 무엇을 묻느냐에 따라 1위가 달라져요. 질문을 누르면 상위 3편이 열려요.</small>
      </h3>
      <p className="qboard__stat">
        질문 {qs.length}개 가운데 <b>{distinct}개</b>에서 1위가 서로 달랐어요. 종합 1위 「{overall}」가 1위로 꼽힌 질문은 {qs.length}개 중 <b>{t1Count}개</b>예요.
      </p>
      <TabList value={val} onChange={setVal} role="tablist" size="md" hasDivider overflow="scroll" aria-label="질문 선택">
        {qs.map((q, i) => (
          <Tab key={i} value={String(i + 1)} label={`Q${i + 1} · ${q.top3[0][0]}`} panelId={`qp-${i + 1}`} />
        ))}
      </TabList>
      <div className="qboard__panels">
        {qs.map((q, i) => {
          const n = i + 1;
          const sel = val === String(n);
          const pos = q.top3.findIndex((t) => t[0] === overall) + 1 || null;
          const mr = q.model_rank || {};
          const mrLine = Object.keys(mr).map((k) => `${MODEL_SHORT[k] || k} ${mr[k]}위`).join(' · ');
          const rscore = q.rank_score || 0;
          const brandsPct = Math.round((100 * (q.brands || 0)) / maxBrands);
          return (
            <section key={n} className="qpanel" id={`qp-${n}`} role="tabpanel" aria-label={`질문 ${n}`} data-qi={n} hidden={!sel}>
              <p className="qpanel__meta">
                질문 {String(n).padStart(2, '0')}/{qs.length} · 답변에 나온 작품 {q.brands}편{mrLine ? ` · AI별 질문 순위 ${mrLine}` : ''}
              </p>
              <h4 className="qpanel__q">
                <a href={`q/${esc(key)}-${n}/index.html`}>{q.text}</a>
              </h4>
              <div className="qstats" role="list" aria-label="이 질문의 숫자">
                <div className="qstat" role="listitem" data-stat="rank-score">
                  <span className="qstat__k">질문 랭킹 점수</span>
                  <span className="qstat__track" aria-hidden="true">
                    <i style={{width: `${rscore}%`}} />
                  </span>
                  <b className="qstat__v tabular">{rscore}</b>
                </div>
                <div className="qstat" role="listitem" data-stat="brands">
                  <span className="qstat__k">답변에 나온 작품</span>
                  <span className="qstat__track" aria-hidden="true">
                    <i style={{width: `${brandsPct}%`}} />
                  </span>
                  <b className="qstat__v tabular">{q.brands}편</b>
                </div>
              </div>
              <ol className="podium">
                {q.top3.map((t, j) => {
                  const w = worksByTitle[t[0]];
                  const sc = workScore(w);
                  return (
                    <li className={'podium__row' + (j === 0 ? ' podium__row--1' : '')} key={j} data-rank={j + 1} style={{'--i': j}}>
                      <span className="podium__r tabular">{String(j + 1).padStart(2, '0')}</span>
                      {w && w.poster ? (
                        <a className="podium__thumb" href={`w/${esc(w.id)}/index.html`} tabIndex={-1} aria-hidden="true">
                          <img src={w.poster} alt="" width="32" height="48" loading="lazy" decoding="async" />
                        </a>
                      ) : null}
                      <span className="podium__main">
                        <span className="podium__line">
                          <span className="podium__name">{t[0]}</span>
                          {j === 0 ? <span className="podium__tag">이 질문의 1위</span> : null}
                        </span>
                        <span className="podium__meter" aria-hidden="true">
                          <i style={{width: `${PODIUM_BAR[j]}%`}} />
                        </span>
                      </span>
                      {sc != null ? (
                        <span className="podium__score tabular" title="이번 주 종합 점수">
                          종합 <b>{Number(sc).toFixed(1)}</b>점
                        </span>
                      ) : null}
                    </li>
                  );
                })}
              </ol>
              <p className="qpanel__cmp">
                {pos === 1
                  ? `종합 1위 「${overall}」가 이 질문에서도 1위예요.`
                  : pos
                  ? `종합 1위 「${overall}」는 이 질문에서 ${pos}위예요.`
                  : `종합 1위 「${overall}」는 이 질문의 상위 3편에 없어요.`}
              </p>
              <div className="links">
                <a className="btn btn--sm" href={`q/${esc(key)}-${n}/index.html`}>
                  이 질문의 답 보기 →
                </a>
                <a
                  className="btn btn--sm btn--ghost"
                  href={qUrl(q.slug)}
                  target="_blank"
                  rel="noopener noreferrer"
                  data-genrank-link="question"
                >
                  GenRank 원문 ↗
                </a>
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
}

export default function TasteApp({ds}) {
  const cat = ds.categories.find((c) => c.key === 'content-tv-kdramas');
  if (!cat || !cat.model_mentions) return null;
  const panel = {};
  ds.meta.panel.forEach((p) => (panel[p.key] = p));
  const top0 = cat.top && cat.top[0] ? ds.works.find((w) => w.id === cat.top[0].work) : null;
  const overall = top0 ? top0.title : '';
  const worksByTitle = {};
  ds.works.forEach((w) => {
    worksByTitle[w.title] = w;
  });
  return (
    <>
      <div className="taste-heat">
        <Heat cat={cat} panel={panel} />
      </div>
      <div className="taste-q">
        <Questions cat={cat} overall={overall} worksByTitle={worksByTitle} />
      </div>
    </>
  );
}
