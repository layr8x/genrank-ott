import React from 'react';

/* v16 — 손으로 그린 단색 라인 아이콘 모음 (16×16 · stroke 1.5px · currentColor).
   UI 버튼·탭·배지의 이모지(⚔️ ⏱ 💰 🔥 ✓ …)를 전부 이 인라인 SVG 로 교체했다.
   아이콘은 장식이라 aria-hidden — 글자 라벨은 그대로 읽힌다.
   scripts/play.py 의 ICONS · scripts/receipt.py 의 ICONS 와 같은 path (SSR↔React 동일). */

const base = {
  viewBox: '0 0 16 16',
  width: 15,
  height: 15,
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.5,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': 'true',
  focusable: 'false',
  className: 'ico',
};

/* ① 10초 배틀 — 포스터 카드 두 장이 나란히 선 모양 (배틀 화면 그 자체) */
export function IconBattle({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <rect x="1.8" y="3.2" width="5.2" height="9.6" rx="1.1" />
      <rect x="9" y="3.2" width="5.2" height="9.6" rx="1.1" />
      <path d="M8 2.2v11.6" strokeDasharray="1.4 1.7" />
    </svg>
  );
}

/* ② 본전 타이머 — 스톱워치 */
export function IconTimer({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <circle cx="8" cy="9.1" r="5.1" />
      <path d="M8 9.1V6.3M8 2.1v1.9M6.1 2.1h3.8M12.4 5.2l1.1-1.1" />
    </svg>
  );
}

/* ③ 누적 절약 — 동전 더미 */
export function IconCoins({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <ellipse cx="8" cy="4.1" rx="4.7" ry="2.2" />
      <path d="M3.3 4.1v3.7c0 1.2 2.1 2.2 4.7 2.2s4.7-1 4.7-2.2V4.1" />
      <path d="M3.3 7.8v3.7c0 1.2 2.1 2.2 4.7 2.2s4.7-1 4.7-2.2V7.8" />
    </svg>
  );
}

/* 연속 주차 — 불꽃 */
export function IconFlame({size = 14}) {
  return (
    <svg {...base} width={size} height={size}>
      <path d="M8 14.2c2.7 0 4.5-1.9 4.5-4.4 0-2.6-2.2-4.1-3.3-6-.5 1.2-1 1.9-2 2.5-.3-1.3-.9-2.6-.9-4-1.4 1.7-2.8 3.7-2.8 7 0 2.9 1.8 4.9 4.5 4.9z" />
      <path d="M8 14.2c1.4 0 2.3-1 2.3-2.3 0-1.3-1.1-2.1-1.6-3.1-.3.8-.7 1.1-1.2 1.4-.4-.3-.7-.8-.8-1.3-.6.9-1 1.9-1 3 0 1.3.9 2.3 2.3 2.3z" />
    </svg>
  );
}

/* 체크 — 「봤어요」·「찜」·「이 브라우저에 저장됨」 */
export function IconCheck({size = 14}) {
  return (
    <svg {...base} width={size} height={size}>
      <path d="M2.9 8.4l3.4 3.3L13.1 4.4" />
    </svg>
  );
}

/* 다시 시도 — 원형 화살표 */
export function IconRetry({size = 14}) {
  return (
    <svg {...base} width={size} height={size}>
      <path d="M13.2 8a5.2 5.2 0 1 1-1.6-3.8" />
      <path d="M13.4 2.6v2.9h-2.9" />
    </svg>
  );
}

/* v17 — 저울 (피고석 · AI 추천 6곳을 견디는 무게) */
export function IconScale({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <path d="M8 2.2v11.4M3.4 13.6h9.2M2.6 4.2h10.8" />
      <path d="M2.8 4.4L1.4 7.8h2.8L2.8 4.4zM13.2 4.4l-1.4 3.4h2.8l-1.4-3.4z" />
    </svg>
  );
}

/* v17 — 시계 (제1호 증거 타임머신) */
export function IconClock({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <circle cx="8" cy="8.8" r="5.2" />
      <path d="M8 5.9v3.1l2 1.3M6.3 1.9h3.4M8 1.9v1.6" />
    </svg>
  );
}

/* v17 — 도장 (제2막 판결 인주 스탬프) */
export function IconStamp({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <path d="M4.5 10.5h7v2.4h-7zM6.2 10.5V6.2h3.6v4.3M5.3 6.2h5.4V3.4H5.3z" />
    </svg>
  );
}

/* v17 — TV (제3막 7일 편성표) */
export function IconTv({size = 15}) {
  return (
    <svg {...base} width={size} height={size}>
      <rect x="2" y="4.4" width="12" height="8" rx="1.2" />
      <path d="M5.8 2.2L8 4.4l2.2-2.2M6.3 14.3h3.4" />
    </svg>
  );
}
