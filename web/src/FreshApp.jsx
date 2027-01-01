import React, {useCallback, useEffect, useRef, useState} from 'react';
import {IconRetry} from './icons.jsx';

/* v16 — 최신 주차 확인 상태 칩 (화면 오른쪽 아래 고정 · 레이아웃 높이 0).
   · 응답이 300ms 넘게 걸리면 스켈레톤 + 「최신 주차 확인 중…」 (느린 응답 로딩)
   · 3.5초 안에 못 받으면 「응답이 느려요…」 + [다시 시도]
   · HTTP 오류 · JSON 파싱 실패 · 네트워크 실패 → 「최신 주차를 불러오지 못했어요…」 + [다시 시도]
   · 오프라인 → 오프라인 안내
   · 성공 → 「최신 주차 확인됨 · 2026-53주」 3.5초 보였다가 사라진다
   어느 상태에서도 앱은 내장 데이터(data/dataset.json · 2026-53주)로 그대로 동작한다. */
export const FRESH_LOADING_MS = 300;
export const FRESH_TIMEOUT_MS = 3500;

export default function FreshApp({ds}) {
  const week = (ds.meta && ds.meta.week_label) || '';
  const [state, setState] = useState('idle'); // idle | loading | ok | slow | error | offline
  const [ready, setReady] = useState(false); // ok 뒤 3.5초 지나면 true (칩 숨김)
  const ctrlRef = useRef(null);
  const hideTimer = useRef(null);

  const check = useCallback(async () => {
    if (ctrlRef.current) ctrlRef.current.abort();
    clearTimeout(hideTimer.current);
    setReady(false);
    const c = new AbortController();
    ctrlRef.current = c;
    let settled = false;
    const loadMs = (typeof window !== 'undefined' && window.__GR_FRESH_LOADING_MS__) || FRESH_LOADING_MS;
    const timeoutMs = (typeof window !== 'undefined' && window.__GR_FRESH_TIMEOUT__) || FRESH_TIMEOUT_MS;
    const loadTimer = setTimeout(() => {
      if (!settled) setState('loading');
    }, loadMs);
    const killTimer = setTimeout(() => {
      if (!settled) c.abort();
    }, timeoutMs);
    if (typeof navigator !== 'undefined' && navigator.onLine === false) {
      settled = true;
      clearTimeout(loadTimer);
      clearTimeout(killTimer);
      setState('offline');
      return;
    }
    try {
      const res = await fetch('assets/freshness.json', {signal: c.signal, cache: 'no-store'});
      if (!res.ok) throw new Error('http ' + res.status);
      const j = await res.json();
      if (!j || !j.verified_at) throw new Error('bad payload');
      settled = true;
      clearTimeout(loadTimer);
      clearTimeout(killTimer);
      setState('ok');
      hideTimer.current = setTimeout(() => setReady(true), 3500);
    } catch (e) {
      if (settled) return;
      settled = true;
      clearTimeout(loadTimer);
      clearTimeout(killTimer);
      if (e && e.name === 'AbortError') setState('slow');
      else setState(typeof navigator !== 'undefined' && navigator.onLine === false ? 'offline' : 'error');
    }
  }, []);

  useEffect(() => {
    check();
    return () => {
      if (ctrlRef.current) ctrlRef.current.abort();
      clearTimeout(hideTimer.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const onOff = () => {
      clearTimeout(hideTimer.current);
      setReady(false);
      setState('offline');
    };
    const onOn = () => check();
    window.addEventListener('offline', onOff);
    window.addEventListener('online', onOn);
    return () => {
      window.removeEventListener('offline', onOff);
      window.removeEventListener('online', onOn);
    };
  }, [check]);

  if (state === 'idle') return null;
  const busy = state === 'loading';
  const showRetry = state === 'slow' || state === 'error' || state === 'offline';
  let msg = '';
  if (state === 'loading') msg = '최신 주차 확인 중…';
  else if (state === 'ok') msg = `최신 주차 확인됨 · ${week}`;
  else if (state === 'slow') msg = `응답이 느려요 — 내장 데이터(${week})로 계속 보여드려요`;
  else if (state === 'offline') msg = `오프라인 — 내장 데이터(${week})로 계속 동작해요`;
  else msg = `최신 주차를 불러오지 못했어요 — 내장 데이터(${week})로 계속 동작해요`;
  const tone = state === 'error' ? 'error' : state === 'slow' || state === 'offline' ? 'warn' : state === 'ok' ? 'ok' : 'load';
  return (
    <div
      className={'freshbar' + (state === 'ok' && ready ? ' is-gone' : '')}
      data-freshbar
      data-fresh-state={state}
      role={state === 'error' ? 'alert' : 'status'}
      aria-live="polite"
      aria-atomic="true"
    >
      <span className="freshbar__dot" data-tone={tone} aria-hidden="true" />
      {busy ? <span className="freshbar__skel" data-freshbar-skel aria-hidden="true" /> : null}
      <span className="freshbar__txt" data-freshbar-txt>{msg}</span>
      {showRetry ? (
        <button type="button" className="freshbar__btn" data-freshbar-retry onClick={check}>
          <IconRetry size={13} />
          <span>다시 시도</span>
        </button>
      ) : null}
    </div>
  );
}
