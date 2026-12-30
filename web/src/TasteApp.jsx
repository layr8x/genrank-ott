import React, {useMemo, useState} from 'react';
import {Table, proportional, pixel} from '@astryxdesign/core/Table';
import {TabList, Tab} from '@astryxdesign/core/TabList';
import {SegmentedControl, SegmentedControlItem} from '@astryxdesign/core/SegmentedControl';

// v6.2 — AI 6곳 이름은 데이터(panel.service · panel.model)를 그대로 쓴다. 범례·열 헤더·드로어가 모두 같은 표기.
const SHORT = {chatgpt: 'ChatGPT', naver_briefing: '네이버 AI 브리핑', claude: 'Claude', gemini: 'Gemini', google_aio: '구글 AI 개요', naver_tab: '네이버 AI탭'};
const TINY = {chatgpt: '챗GPT', naver_briefing: '네이버', claude: '클로드', gemini: 'Gemini', google_aio: '구글', naver_tab: 'AI탭'};
const MODEL_SHORT = {gemini: 'Gemini', claude: 'Claude', chatgpt: 'ChatGPT'};

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
}

/* ── AI 6곳 표심 (Astryx Table) ──────────────────────────── */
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
    if (!sel) {
      const top = [...mm.rows].sort((a, b) => sum(b.counts) - sum(a.counts) || Math.max(...b.counts) - Math.max(...a.counts))[0];
      const mentioned = top.counts.filter((c) => c > 0).length;
      return (
        <>
          <span className="heat__hint">칸을 누르면 그 AI가 많이 부른 작품을, 작품 이름을 누르면 6곳의 선택을 알려 드려요. 두 번 누르면 풀려요.</span>{' '}
          예: 「{top.name}」은 6곳 중 {mentioned}곳이 이야기했어요.
        </>
      );
    }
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
      const first = mm.rows[0];
      return (
        <>
          <b>{names[i]}</b> — 이 {mm.rows.length}편에서 합쳐 {total}회 이야기했어요
          {zeros.length ? ` · 한 번도 안 부른 작품 ${zeros.length}편(${zeros.join(' · ')})` : ` · ${mm.rows.length}편 모두에서 이야기했어요`}
          {' · '}가장 많이 부른 작품 「{top}」 {topc}회{first ? ` · 종합 1위 「${first.name}」는 ${first.counts[i]}회` : ''}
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
        <b>「{r.name}」</b> — 6곳 중 {mentioned}곳이 이야기했어요 · 가장 많이 부른 곳 {maxN.join(' · ')} {max}회 ·{' '}
        {min === 0 ? '한 번도 안 부른 곳 ' : '가장 적게 부른 곳 '}
        {minN.join(' · ')} {min}회
      </>
    );
  }, [sel, mm, names]);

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
      cols.push({
        key: 'c' + i,
        header: (
          <button
            type="button"
            className={'heat__col' + (sel && sel.type === 'col' && sel.idx === i ? ' is-on' : '')}
            data-heat-col={i}
            data-name={p.service}
            aria-pressed={!!(sel && sel.type === 'col' && sel.idx === i)}
            onClick={() => toggleCol(i)}
          >
            <span className="heat__long">{p.service}</span>
            <span className="heat__short">{SHORT[k] || p.service}</span>
            <span className="heat__tiny">{TINY[k] || SHORT[k] || p.service}</span>
            <small>{p.model}</small>
          </button>
        ),
        width: proportional(1, {minWidth: 58}),
        align: 'center',
        renderCell: (r) => {
          const v = r.counts[i];
          const lv = lvl(v);
          const cls =
            'heat__cell h' + lv +
            (sel && sel.type === 'col' && sel.idx === i ? ' col-hi' : '') +
            (sel && sel.type === 'row' && sel.idx === r.id ? ' row-hi' : '');
          return <span className={cls}>{v}</span>;
        },
      });
    });
    cols.push({
      key: 'agree',
      header: <span className="heat__agreeh">이야기한 곳</span>,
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
      <div className="heat__cap blocktitle">
        AI 6곳이 이 작품을 이야기한 횟수
        <small>
          {cat.label} 상위 {mm.rows.length}편 · {mm.window} 답변 기준 · 칸이 밝을수록 많이 이야기했어요 · 칸이나 작품 이름을 눌러 보세요
        </small>
      </div>
      <div className="heat__bar">
        <div className="heat__legend" aria-label="색 범례">
          <span className="heat__lg"><i className="h0" />0회</span>
          <span className="heat__lg"><i className="h1" />1–{b1}</span>
          <span className="heat__lg"><i className="h2" />{b1 + 1}–{b2}</span>
          <span className="heat__lg"><i className="h3" />{b2 + 1}–{b3}</span>
          <span className="heat__lg"><i className="h4" />{b3 + 1}–{maxc}</span>
          <span className="heat__lgu">{mm.unit}</span>
        </div>
        <SegmentedControl label="정렬" value={sortMode} onChange={setSortMode} size="sm">
          <SegmentedControlItem value="rank" label="순위대로" />
          <SegmentedControlItem value="split" label="의견이 갈린 순" />
        </SegmentedControl>
      </div>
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

/* ── 질문 보드 (Astryx TabList) ──────────────────────────── */
function Questions({cat, overall}) {
  const qs = cat.questions || [];
  const key = cat.key;
  const [val, setVal] = useState('1');
  if (!qs.length) return null;
  const distinct = new Set(qs.map((q) => q.top3[0][0])).size;
  const t1Count = qs.filter((q) => q.top3[0][0] === overall).length;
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
          return (
            <section key={n} className="qpanel" id={`qp-${n}`} role="tabpanel" aria-label={`질문 ${n}`} data-qi={n} hidden={!sel}>
              <p className="qpanel__meta">
                질문 {String(n).padStart(2, '0')}/{qs.length} · 답변에 나온 작품 {q.brands}편{mrLine ? ` · AI별 질문 순위 ${mrLine}` : ''}
              </p>
              <h4 className="qpanel__q">
                <a href={`q/${esc(key)}-${n}/index.html`}>{q.text}</a>
              </h4>
              <ol className="podium">
                {q.top3.map((t, j) => (
                  <li className={'podium__row' + (j === 0 ? ' podium__row--1' : '')} key={j}>
                    <span className="podium__r">{j + 1}</span>
                    <span className="podium__name">{t[0]}</span>
                    {j === 0 ? <span className="podium__tag">이 질문의 1위</span> : null}
                  </li>
                ))}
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
  return (
    <>
      <div className="taste-heat">
        <Heat cat={cat} panel={panel} />
      </div>
      <div className="taste-q">
        <Questions cat={cat} overall={overall} />
      </div>
    </>
  );
}
