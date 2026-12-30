import React from 'react';
import logos from './logos.json';

/* v4 OTT 미니 마크 — 배경 없는 단일 컬러(currentColor) 벡터 심볼.
   단일 원본 web/src/logos.json 을 build_site.py(SSR 인라인 SVG) 와 함께 읽는다.
   size 는 높이(px). YouTube 처럼 가로로 긴 마크는 비율에 맞춰 width 가 커진다. */
export function OttMark({k, size = 14, className = ''}) {
  const m = logos.marks[k];
  if (!m) return null;
  const [vx, vy, vw, vh] = m.vb;
  const w = vw === vh ? size : Math.round((size * vw / vh) * 10) / 10;
  return (
    <svg
      className={'ottmark ottmark--' + k + (className ? ' ' + className : '')}
      viewBox={`${vx} ${vy} ${vw} ${vh}`}
      width={w}
      height={size}
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
      dangerouslySetInnerHTML={{__html: m.body}}
    />
  );
}

export {logos as LOGOS};
