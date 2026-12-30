import React from 'react';
import {createRoot} from 'react-dom/client';
import '@astryxdesign/core/astryx.css';
import './cinema.built.css'; // `astryx theme build` 결과 — @layer reset, astryx-base, astryx-theme
import {Theme} from '@astryxdesign/core/theme';
import {genrankCinemaTheme} from './genrank-cinema.js';
import HomeApp from './HomeApp.jsx';
import TasteApp from './TasteApp.jsx';
import DataApp from './DataApp.jsx';

// 홈의 서버 렌더(SSR) 마크업은 검색엔진·노스크립트용으로 남겨 두고,
// React 19 + Astryx 아일랜드가 같은 데이터(#dataset)로 컨트롤·목록·계산기·공유 카드·표심·질문 보드를 다시 그린다.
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
    ['listSeg', 'listFilters', 'allGrid', 'emptySlot', 'addOneApp', 'shareApp'].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = '';
    });
    const tasteEl = document.getElementById('tasteApp');
    if (tasteEl) tasteEl.innerHTML = '';
    const dataEl = document.getElementById('dataApp');
    let techHtml = '';
    if (dataEl) {
      const src = dataEl.querySelector('.tech__src');
      techHtml = src ? src.innerHTML : '';
      dataEl.innerHTML = '';
    }
    const render = (el, node) =>
      createRoot(el).render(
        <Theme theme={genrankCinemaTheme} mode="dark">
          {node}
        </Theme>
      );
    render(heroApp, <HomeApp ds={ds} />);
    if (tasteEl) render(tasteEl, <TasteApp ds={ds} />);
    if (dataEl) render(dataEl, <DataApp techHtml={techHtml} />);
  }
}
