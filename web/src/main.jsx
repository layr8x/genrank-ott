import React from 'react';
import {createRoot} from 'react-dom/client';
import '@astryxdesign/core/astryx.css';
import './cinema.built.css'; // `astryx theme build` 결과 — @layer reset, astryx-base, astryx-theme
import {Theme} from '@astryxdesign/core/theme';
import {genrankCinemaTheme} from './genrank-cinema.js';
import HeroApp, {loadInitialState} from './HeroApp.jsx';
import ProofApp from './ProofApp.jsx';
import WeeklyApp from './WeeklyApp.jsx';
import {initState} from './store.js';
import TasteApp from './TasteApp.jsx';
import DataApp from './DataApp.jsx';
import InsightsApp from './InsightsApp.jsx';
import StatusApp from './StatusApp.jsx';
import PlayApp from './PlayApp.jsx';
import CourtApp from './CourtApp.jsx';
import ScheduleApp from './ScheduleApp.jsx';
import FreshApp from './FreshApp.jsx';

/* v9 — React ErrorBoundary: 렌더 중 오류가 나도 흰 화면 대신 「문제가 생겼어요 · 새로고침」을 보여 준다. */
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = {err: null};
  }
  static getDerivedStateFromError(err) {
    return {err};
  }
  componentDidCatch(err) {
    try {
      // 테스트·모니터링용 표시 (화면에는 노출하지 않음)
      window.__GR_LAST_ERROR__ = String((err && err.message) || err);
    } catch (e) {
      /* ignore */
    }
  }
  render() {
    if (this.state.err) {
      return (
        <div className="errbox" role="alert" data-error-boundary>
          <p className="errbox__t">문제가 생겼어요</p>
          <p className="errbox__d">화면을 그리는 중 오류가 났어요. 새로고침하면 내장 데이터로 다시 열려요.</p>
          <button type="button" className="errbox__btn" onClick={() => window.location.reload()}>
            새로고침
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

// 홈의 서버 렌더(SSR) 마크업은 검색엔진·노스크립트용으로 남겨 두고,
// React 19 + Astryx 아일랜드가 같은 데이터(#dataset)로 컨트롤·목록·계산기·표심·질문 보드를 다시 그린다.
const dsNode = document.getElementById('dataset');
const heroApp = document.getElementById('heroApp');

if (dsNode && heroApp) {
  let ds;
  try {
    ds = JSON.parse(dsNode.textContent);
  } catch (e) {
    ds = null;
  }
  if (ds) {
    /* v13 — 첫 방문이면 예시 미리보기(티빙 + 디즈니+)로 시작한다. 쿼리·저장값이 있으면 그 선택을 그대로 쓴다. */
    initState(loadInitialState(ds.otts.map((o) => o.key)));
    const tasteEl = document.getElementById('tasteApp');
    if (tasteEl) tasteEl.innerHTML = '';
    const insEl = document.getElementById('insightsApp');
    if (insEl) insEl.innerHTML = '';
    const statusEl = document.getElementById('statusHost');
    if (statusEl) statusEl.innerHTML = '';
    const dataEl = document.getElementById('dataApp');
    let techHtml = '';
    if (dataEl) {
      const src = dataEl.querySelector('.tech__src');
      techHtml = src ? src.innerHTML : '';
      dataEl.innerHTML = '';
    }
    const render = (el, node, themed = true) =>
      createRoot(el).render(
        <ErrorBoundary>
          {themed ? (
            <Theme theme={genrankCinemaTheme} mode="dark">
              {node}
            </Theme>
          ) : (
            node
          )}
        </ErrorBoundary>
      );
    /* v17 — 제1막 AI 추천 청문회(호외 마스트 + 피고석 + 타임머신 + 감사 4장) */
    const courtEl = document.getElementById('courtApp');
    if (courtEl) render(courtEl, <CourtApp ds={ds} />, false);
    render(heroApp, <HeroApp ds={ds} />);
    /* v17 — 제3막 내 OTT 7일 TV 편성표 */
    const schedEl = document.getElementById('scheduleApp');
    if (schedEl) render(schedEl, <ScheduleApp ds={ds} />, false);
    const proofEl = document.getElementById('proofApp');
    if (proofEl) render(proofEl, <ProofApp ds={ds} />);
    const weeklyEl = document.getElementById('weeklyApp');
    if (weeklyEl) render(weeklyEl, <WeeklyApp ds={ds} />);
    if (insEl) render(insEl, <InsightsApp ds={ds} />);
    if (tasteEl) render(tasteEl, <TasteApp ds={ds} />);
    if (dataEl) render(dataEl, <DataApp techHtml={techHtml} />);
    if (statusEl) render(statusEl, <StatusApp ds={ds} />, false);
    /* v15 — 영수증 바로 아래 「오늘의 놀이 · 내 기록」 아일랜드 */
    const playEl = document.getElementById('playApp');
    if (playEl) render(playEl, <PlayApp ds={ds} />);
    /* v16 — 최신 주차 확인 상태 칩 (느린 응답 · 실패 · 오프라인 안내 + 다시 시도) */
    const freshEl = document.getElementById('freshHost');
    if (freshEl) render(freshEl, <FreshApp ds={ds} />, false);
  }
}
