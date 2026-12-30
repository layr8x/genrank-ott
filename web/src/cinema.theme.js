// Astryx 테마 소스 — `astryx theme build src/cinema.theme.js --out src/cinema.built.css` 로
// 정적 CSS(@layer astryx-theme)와 빌드 모듈을 만든다. (프로덕션 권장 경로)
import {defineTheme} from '@astryxdesign/core/theme';
import {gothicTheme} from '@astryxdesign/theme-gothic/built';

export const cinema = defineTheme({
  name: 'genrank-cinema',
  extends: gothicTheme,
  tokens: {
    '--color-background-body': '#0D0E10',
    '--color-background-surface': '#14161A',
    '--color-background-card': '#14161A',
    '--color-background-muted': '#1B1E24',
    '--color-background-popover': '#1B1E24',
    '--color-text-primary': '#F5F5F4',
    '--color-text-secondary': '#B4B9C0',
    '--color-text-disabled': '#6B7078',
    '--color-text-accent': '#F5F5F4',
    '--color-accent': '#F5F5F4',
    '--color-on-accent': '#0D0E10',
    '--color-border': '#26292E',
    '--color-border-emphasized': '#3A3E45',
    '--color-border-control': '#4A4F58',
    '--color-text-success': '#4ADE80',
    '--color-success': '#4ADE80',
    '--font-family-body': 'Pretendard, "Apple SD Gothic Neo", sans-serif',
    '--font-family-heading': 'Pretendard, "Apple SD Gothic Neo", sans-serif',
  },
});
