import React, {useCallback, useEffect, useMemo, useRef, useState} from 'react';

/* ── v9 데이터 신선도 + 최신 확인 (실제 런타임 fetch · AbortController 타임아웃 · 재시도) ──
   · 미리 담아 둔 데이터(SSR 데이터)으로 항상 먼저 보여 준다 — fetch 가 늦거나 실패해도 화면은 그대로.
   · assets/freshness.json 을 3.5초 안에 못 받으면 「응답이 느려요…」, 실패하면 오류 배너 + 「다시 시도」.
   · 확인일이 오늘보다 10일 넘게 오래되면 조용히 경고한다. */
export default function StatusApp({ds}) {
  const verified = (ds.meta && ds.meta.availability_verified_at) || '';
  const week = (ds.meta && ds.meta.week_label) || '';
  const edition = (ds.meta && ds.meta.edition_date) || '';
  const [state, setState] = useState('idle'); // idle | checking | ok | slow | error
  const [msg, setMsg] = useState(`미리 담아 둔 데이터(${verified} 확인)으로 바로 보여 드려요.`);
  const [checkedWeek, setCheckedWeek] = useState('');
  const ctrlRef = useRef(null);

  const staleDays = useMemo(() => {
    if (!verified) return 0;
    const a = new Date(verified + 'T00:00:00');
    const override = typeof window !== 'undefined' ? window.__GR_TODAY__ : null;
    const b = override ? new Date(override + 'T00:00:00') : new Date();
    if (isNaN(a.getTime()) || isNaN(b.getTime())) return 0;
    return Math.floor((b.getTime() - a.getTime()) / 86400000);
  }, [verified]);

  const check = useCallback(async () => {
    if (ctrlRef.current) ctrlRef.current.abort();
    const c = new AbortController();
    ctrlRef.current = c;
    setState('checking');
    setMsg('최신 정보를 확인하는 중…');
    const timeoutMs = (typeof window !== 'undefined' && window.__GR_FRESH_TIMEOUT__) || 3500;
    const timer = setTimeout(() => c.abort(), timeoutMs);
    try {
      const res = await fetch('assets/freshness.json', {signal: c.signal, cache: 'no-store'});
      clearTimeout(timer);
      if (!res.ok) throw new Error('http ' + res.status);
      const j = await res.json();
      if (!j || !j.verified_at) throw new Error('bad payload');
      setState('ok');
      setCheckedWeek(j.week_label || '');
      setMsg(`방금 확인했어요 — 최신 데이터예요 (${j.verified_at} 기준 · ${j.week_label || week}).`);
    } catch (e) {
      clearTimeout(timer);
      if (e && e.name === 'AbortError') {
        setState('slow');
        setMsg(`응답이 느려요… 미리 담아 둔 데이터(${verified} 확인)으로 계속 보여 드려요.`);
      } else {
        setState('error');
        setMsg(`최신 확인에 실패했어요 — 미리 담아 둔 데이터(${verified} 확인)으로 계속 볼 수 있어요.`);
      }
    }
  }, [verified, week]);

  useEffect(() => {
    check();
    return () => {
      if (ctrlRef.current) ctrlRef.current.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const btnLabel = state === 'checking' ? '확인 중…' : state === 'slow' || state === 'error' ? '다시 시도' : '최신 확인';
  const dotState = state === 'error' ? 'error' : state === 'slow' ? 'warn' : 'ok';
  return (
    <>
      <div className="fresh" id="statusApp" data-fresh data-fresh-state={state}>
        <div className="fresh__main">
          <span className="fresh__dot" data-fresh-dot data-state={dotState} aria-hidden="true" />
          <span className="fresh__k">데이터 신선도</span>
          <span className="fresh__v">
            GenRank.com <b>{week}</b> ({edition}) · OTT 정보 <b>{verified}</b> 확인
            {checkedWeek ? <em className="fresh__ok" data-fresh-ok> · 최신 확인 {checkedWeek}</em> : null}
          </span>
        </div>
        <button
          type="button"
          className={'btn btn--sm fresh__btn' + (state === 'slow' || state === 'error' ? ' fresh__btn--retry' : '')}
          id="freshCheck"
          data-fresh-check
          disabled={state === 'checking'}
          onClick={check}
        >
          {btnLabel}
        </button>
        <p
          className={'fresh__msg fresh__msg--' + state}
          id="freshMsg"
          role={state === 'error' ? 'alert' : 'status'}
          aria-live="polite"
        >
          {msg}
        </p>
      </div>
      {staleDays > 10 ? (
        <p className="fresh__stale" data-fresh-stale={staleDays}>
          데이터가 {staleDays}일 지났어요 — 새 주차가 나왔을 수 있어요. 위 「최신 확인」을 눌러 보세요.
        </p>
      ) : null}
    </>
  );
}
