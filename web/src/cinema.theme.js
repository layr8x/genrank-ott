// Astryx 테마 소스 — `astryx theme build src/cinema.theme.js --out src/cinema.built.css` 로
// 정적 CSS(@layer astryx-theme)와 빌드 모듈(genrank-cinema.js)을 만든다. (프로덕션 권장 경로)
//
// Art Direction v4 — "시네마 매거진" (Apple TV+ · MUBI · A24 에디토리얼)
//   · v7 — 3단 표면 대비: 캔버스 #06070A < 섹션/컨트롤 #101218 < 카드/버튼 면 #181B24 (호버 #212531).
//     화면의 주인공은 포스터 카드이고 UI 면은 밝기 차이만으로 덩어리가 0.1초에 분리된다.
//   · Bootstrap(assets/style.css :root) 과 같은 값을 유지해 하이드레이션 전후가 같다.
//   · 컴포넌트 스킨은 여기 `components` 에서 Astryx 네이티브 방식으로 조율한다(별도 !important 덮어쓰기 최소화).
import {defineTheme} from '@astryxdesign/core/theme';
import {gothicTheme} from '@astryxdesign/theme-gothic/built';

export const cinema = defineTheme({
  name: 'genrank-cinema',
  extends: gothicTheme,
  tokens: {
    /* surfaces — v7 3단 표면 대비: 캔버스 #06070A · 섹션/컨트롤 #101218 · 카드/버튼 면 #181B24 */
    '--color-background-body': '#06070A',
    '--color-background-surface': '#101218',
    '--color-background-card': '#181B24',
    '--color-background-muted': '#101218',
    '--color-background-popover': '#1A1E28',
    /* ink */
    '--color-text-primary': '#F5F5F4',
    '--color-text-secondary': '#A3A9B1',
    '--color-text-disabled': '#80858E',
    '--color-text-accent': '#F5F5F4',
    '--color-accent': '#F5F5F4',
    '--color-on-accent': '#0B0C0E',
    '--color-accent-muted': '#F5F5F41a',
    '--color-neutral': '#F5F5F414',
    /* hairlines */
    '--color-border': '#242832',
    '--color-border-emphasized': '#343A47',
    '--color-border-control': '#4A5160',
    /* status */
    '--color-text-success': '#4ADE80',
    '--color-success': '#4ADE80',
    '--color-text-error': '#FFB2B8',
    '--color-warning': '#F2C00B',
    /* type — Pretendard 단일 */
    '--font-family-body': 'Pretendard, "Apple SD Gothic Neo", sans-serif',
    '--font-family-heading': 'Pretendard, "Apple SD Gothic Neo", sans-serif',
    /* editorial display steps (theme-local 확장 스텝) */
    '--font-size-6xl': '3.125rem',
    '--font-size-7xl': '3.75rem',
    '--text-hero-size': 'clamp(2.25rem, 4.25vw, 4.1rem)',
    '--text-hero-leading': '1.08',
    '--text-hero-tracking': '-0.04em',
  },
  components: {
    /* OTT 필터 독 · 히어로 챕터 스위처 — 같은 ToggleButton, 두 맥락을 모두 받는 초슬림 알약 */
    'toggle-button-group': {
      base: {display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap'},
    },
    'toggle-button': {
      base: {
        height: '36px',
        minHeight: '36px',
        paddingInline: '12px',
        borderRadius: '9999px',
        border: '1px solid transparent',
        backgroundColor: 'transparent',
        color: 'var(--color-text-secondary)',
        fontFamily: 'var(--font-family-body)',
        fontSize: '13.5px',
        fontWeight: '600',
        letterSpacing: '-0.01em',
        gap: '7px',
      },
    },
    /* 전체 목록 · 표심 정렬의 세그먼트 필 */
    'segmented-control': {
      base: {
        height: 'auto',
        padding: '0',
        gap: '6px',
        backgroundColor: 'transparent',
        borderRadius: '0',
      },
    },
    'segmented-control-item': {
      base: {
        height: '32px',
        paddingInline: '12px',
        borderRadius: '9999px',
        border: '1px solid var(--color-border-emphasized)',
        backgroundColor: 'transparent',
        color: 'var(--color-text-secondary)',
        fontFamily: 'var(--font-family-body)',
        fontSize: '13px',
        fontWeight: '500',
        fontVariantNumeric: 'tabular-nums',
      },
      selected: {
        backgroundColor: 'var(--color-accent)',
        color: 'var(--color-on-accent)',
        borderColor: 'var(--color-accent)',
        fontWeight: '600',
      },
    },
    'badge': {
      base: {
        borderRadius: '9999px',
        fontFamily: 'var(--font-family-body)',
        fontWeight: '600',
        letterSpacing: '-0.01em',
      },
      'variant:success': {
        backgroundColor: 'rgba(74, 222, 128, 0.14)',
        color: '#6EE79A',
        border: '1px solid rgba(74, 222, 128, 0.32)',
      },
      'variant:neutral': {
        backgroundColor: 'rgba(245, 245, 244, 0.08)',
        color: '#E4E6E9',
        border: '1px solid rgba(255, 255, 255, 0.16)',
      },
      'variant:warning': {
        backgroundColor: 'rgba(242, 192, 11, 0.14)',
        color: '#F4D582',
        border: '1px solid rgba(242, 192, 11, 0.3)',
      },
    },
    'button': {
      base: {
        borderRadius: '8px',
        fontFamily: 'var(--font-family-body)',
        letterSpacing: '-0.01em',
      },
    },
    'progress-bar': {base: {width: '100%'}},
    'progress-bar-track': {base: {backgroundColor: 'rgba(245,245,244,0.08)', borderRadius: '0'}},
    'progress-bar-fill': {base: {backgroundColor: '#F5F5F4'}},
    'text-input': {
      base: {
        height: '32px',
        borderRadius: '9999px',
        border: '1px solid var(--color-border-emphasized)',
        backgroundColor: 'transparent',
        fontFamily: 'var(--font-family-body)',
        fontSize: '13px',
      },
    },
    /* 시네마 매거진 다크 서페이스 — 떠 있는 레이어는 전부 같은 유리·헤어라인 규칙 */
    'popover': {
      base: {
        backgroundColor: '#1A1E28',
        border: '1px solid var(--color-border-emphasized)',
        borderRadius: '14px',
        boxShadow: 'var(--shadow-high)',
        padding: '16px',
      },
    },
    'tooltip': {
      base: {
        backgroundColor: '#262B36',
        color: '#F5F5F4',
        border: '1px solid rgba(255,255,255,0.12)',
        borderRadius: '8px',
        padding: '6px 10px',
        fontFamily: 'var(--font-family-body)',
        fontSize: '12px',
        lineHeight: '1.45',
        boxShadow: 'var(--shadow-med)',
        maxWidth: '280px',
        whiteSpace: 'normal',
      },
    },
    'hover-card': {
      base: {
        backgroundColor: '#1A1E28',
        border: '1px solid var(--color-border-emphasized)',
        borderRadius: '14px',
        boxShadow: 'var(--shadow-high)',
        padding: '12px',
      },
    },
    'toast': {
      base: {
        backgroundColor: '#181B24',
        color: '#F5F5F4',
        border: '1px solid #343A47',
        borderRadius: '10px',
        boxShadow: '0 20px 48px -18px rgba(0,0,0,.9)',
        fontFamily: 'var(--font-family-body)',
      },
    },
    'drawer': {
      base: {
        backgroundColor: '#0A0C10',
        color: 'var(--color-text-primary)',
        borderLeft: '1px solid var(--color-border)',
      },
    },
    'collapsible-trigger': {
      base: {
        width: '100%',
        padding: '18px 4px',
        border: '0',
        backgroundColor: 'transparent',
        color: 'var(--color-text-primary)',
        fontFamily: 'var(--font-family-body)',
        fontSize: '14px',
        fontWeight: '600',
        letterSpacing: '-0.01em',
        borderRadius: '8px',
      },
    },
    'collapsible-content': {base: {padding: '0'}},
    'tab': {
      base: {
        fontFamily: 'var(--font-family-body)',
        fontSize: '13.5px',
        fontWeight: '500',
        letterSpacing: '-0.01em',
        color: 'var(--color-text-secondary)',
      },
      selected: {color: 'var(--color-text-primary)', fontWeight: '700'},
    },
    'table-scroll-wrapper': {
      base: {borderRadius: 'var(--radius-container)'},
    },
    'table': {base: {backgroundColor: 'transparent', width: '100%'}},
    'table-header-cell': {base: {backgroundColor: 'transparent', borderBottom: '1px solid var(--color-border)', padding: '0'}},
    'table-cell': {base: {backgroundColor: 'transparent', borderBottom: '1px solid var(--color-border)', padding: '0'}},
    'table-row': {base: {backgroundColor: 'transparent'}},
  },
});
