// 공유 이미지 캔버스 (1080×1350) — 브랜드 심볼·워드마크 + 실제 OTT 미니 마크(투명 배경 단색 벡터)를 그린다.
import logos from './logos.json';

const CARD = {
  W: 1080, H: 1350,
  BG: '#08090B', INK: '#F5F5F4', INK2: '#B4B9C0', MUTED: '#8A8F98', DIM: '#5C6068',
  LINE: '#26292E', OK: '#4ADE80', REST: '#B4B9C0',
};
const F = '"Pretendard", "Apple SD Gothic Neo", sans-serif';
const fnt = (weight, size) => `${weight} ${size}px ${F}`;

function rr(ctx, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function fitText(ctx, text, weight, size, minSize, maxW) {
  let s = size;
  ctx.font = fnt(weight, s);
  while (s > minSize && ctx.measureText(text).width > maxW) {
    s -= 1;
    ctx.font = fnt(weight, s);
  }
  let w = ctx.measureText(text).width;
  if (w <= maxW) return {size: s, text};
  let t = text;
  while (t.length > 1 && ctx.measureText(t + '…').width > maxW) t = t.slice(0, -1);
  return {size: s, text: t + '…'};
}

export function markWidth(key, size) {
  const m = logos.marks[key];
  if (!m) return size;
  return (size * m.vb[2]) / m.vb[3];
}

export function drawLogo(ctx, key, imgs, x, y, size, alpha = 0.94) {
  // v5 — 투명 배경 단색 벡터 마크를 실제 가로세로 비율 그대로 그린다(size = 높이).
  const img = imgs && imgs[key];
  const m = logos.marks[key];
  if (!img || !m) return 0;
  const w = markWidth(key, size);
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.drawImage(img, x, y, w, size);
  ctx.restore();
  return w;
}

export function drawShareCard(canvas, m, imgs) {
  const ctx = canvas.getContext('2d');
  const W = CARD.W, H = CARD.H, M = 72;
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = CARD.BG;
  ctx.fillRect(0, 0, W, H);

  ctx.strokeStyle = CARD.LINE;
  ctx.lineWidth = 2;
  rr(ctx, 28, 28, W - 56, H - 56, 18);
  ctx.stroke();

  // ── 헤더: 브랜드 심볼 + 두 가지 무게의 워드마크 ──
  if (imgs && imgs.__mark) {
    ctx.drawImage(imgs.__mark, M, 70, 38, 38);
  }
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillStyle = CARD.INK;
  ctx.font = fnt(700, 27);
  const w1 = ctx.measureText('1위인데,').width;
  const sp = ctx.measureText(' ').width * 1.15;
  ctx.fillText('1위인데,', M + 50, 89);
  ctx.fillStyle = CARD.INK2;
  ctx.font = fnt(450, 27);
  ctx.fillText('못 봅니다', M + 50 + w1 + sp, 89);
  ctx.fillStyle = CARD.MUTED;
  ctx.font = fnt(500, 20);
  ctx.textAlign = 'right';
  ctx.fillText('GenRank.com ' + m.week, W - M, 89);
  ctx.strokeStyle = CARD.LINE;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(M, 128);
  ctx.lineTo(W - M, 128);
  ctx.stroke();

  // ── 스코프 줄: 내 OTT: [로고] 이름 — OTT 7곳을 모두 골라도 카드 폭 안에 들어오게 자동 축소 ──
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  let sx = M;
  const scopeY = 186;
  const scopeMaxW = W - 2 * M;
  if (m.none) {
    const yw = drawLogo(ctx, 'youtube', imgs, sx, scopeY - 15, 30);
    sx += yw + 8;
    ctx.fillStyle = CARD.INK2;
    ctx.font = fnt(600, 24);
    ctx.fillText('구독 없음 · 유튜브에서 무료만', sx, scopeY);
    sx += ctx.measureText('구독 없음 · 유튜브에서 무료만').width;
  } else if (!m.scopeKeys.length) {
    ctx.fillStyle = CARD.INK2;
    ctx.font = fnt(500, 22);
    ctx.fillText('국내 OTT 전체 기준', sx, scopeY);
  } else {
    // 1차 측정 → 폭을 넘으면 비율을 줄여 다시 그린다
    const layout = (f) => {
      const logoH = 30 * f;
      const nameFont = fnt(650, 24 * f);
      const leadFont = fnt(500, 22 * f);
      ctx.font = leadFont;
      const leadW = ctx.measureText('내 OTT:').width;
      const items = m.scopeKeys.map((k) => {
        const nm = m.namesByKey[k] || k;
        ctx.font = nameFont;
        return {k, nm, logoW: markWidth(k, logoH), nameW: ctx.measureText(nm).width};
      });
      const gapLogo = 8 * f, gapItem = (8 + 6 + 14) * f;
      const total = leadW + 14 * f + items.reduce((a, it) => a + it.logoW + gapLogo + it.nameW + gapItem, 0) - gapItem;
      return {logoH, nameFont, leadFont, leadW, items, gapLogo, gapItem, total};
    };
    let f = 1;
    let L = layout(f);
    while (L.total > scopeMaxW && f > 0.55) {
      f = Math.max(0.55, f - 0.05);
      L = layout(f);
    }
    ctx.fillStyle = CARD.MUTED;
    ctx.font = L.leadFont;
    ctx.fillText('내 OTT:', sx, scopeY);
    sx += L.leadW + 14 * f;
    L.items.forEach((it, ki) => {
      if (ki) sx += 14 * f;
      drawLogo(ctx, it.k, imgs, sx, scopeY - L.logoH / 2, L.logoH);
      sx += it.logoW + L.gapLogo;
      ctx.fillStyle = CARD.INK;
      ctx.font = L.nameFont;
      ctx.fillText(it.nm, sx, scopeY);
      sx += it.nameW + 8 * f;
    });
  }

  // ── 큰 숫자 ──
  ctx.textBaseline = 'alphabetic';
  ctx.textAlign = 'left';
  const bigVal = m.none ? m.free : m.watch;
  const bigN = String(bigVal);
  const bigMax = ' / ' + m.total;
  ctx.fillStyle = CARD.INK;
  ctx.font = fnt(800, 118);
  const nw = ctx.measureText(bigN).width;
  ctx.fillText(bigN, M - 4, 310);
  ctx.fillStyle = CARD.MUTED;
  ctx.font = fnt(600, 44);
  const mw = ctx.measureText(bigMax).width;
  ctx.fillText(bigMax, M + nw + 6, 310);
  ctx.fillStyle = CARD.INK;
  ctx.font = fnt(600, 34);
  ctx.fillText(m.none ? '편 무료로 볼 수 있어요' : '볼 수 있어요', M + nw + mw + 26, 308);

  ctx.fillStyle = CARD.MUTED;
  ctx.font = fnt(400, 22);
  const parts = [];
  if (m.free && !m.none) parts.push('유튜브에서 무료 ' + m.free + '편');
  if (m.miss) parts.push('볼 수 없어요 ' + m.miss + '편');
  parts.push('AI 6곳이 꼽은 1위 ' + m.total + '편');
  ctx.fillText(parts.join('  ·  '), M, 358);

  // ── 9편 리스트 ──
  const top = 410;
  let rowH = Math.floor((H - 170 - top) / Math.max(m.rows.length, 1));
  rowH = Math.min(rowH, 88);
  // v6.1 — 제목과 오른쪽 “어디서 보나” 블록 사이 최소 여백(px). 행마다 실제 폭을 재서 보장한다.
  const TITLE_GAP = 28;
  const layout = [];
  m.rows.forEach((r, i) => {
    const y = top + i * rowH;
    ctx.strokeStyle = CARD.LINE;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(M, y);
    ctx.lineTo(W - M, y);
    ctx.stroke();
    const mid = y + rowH / 2 + 1;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';
    ctx.fillStyle = CARD.DIM;
    ctx.font = fnt(600, 20);
    ctx.fillText((i + 1 < 10 ? '0' : '') + (i + 1), M, mid);
    ctx.fillStyle = CARD.MUTED;
    ctx.font = fnt(500, 19);
    const cw = 140;
    ctx.fillText(r.cat, M + 44, mid);

    // v5.1 — 활성 OTT 를 3개로 자르지 않고 전부 그린다(04 언내추럴 = 넷플릭스·티빙·웨이브·왓챠 4개).
    // v6.1 — 오른쪽 블록(점 + 문구 + 마크)의 실제 폭을 먼저 재고, 제목은 그 왼쪽에서
    // TITLE_GAP(≥28px)을 남기는 폭 안에서만 fitText 로 글자 크기를 줄이거나 말줄임한다.
    const logos = r.logos || [];
    const LS = 26, LGAP = 8;
    const widths = logos.map((k) => markWidth(k, LS));
    const lw = widths.reduce((a, b) => a + b, 0) + Math.max(0, logos.length - 1) * LGAP;

    let wt = null;
    let whereW = 0;
    let rightLeft = W - M;
    if (r.cls === 'off') {
      const veil = r.veil || '볼 수 없어요';
      ctx.font = fnt(500, 20);
      whereW = ctx.measureText(veil).width;
      rightLeft = W - M - whereW;
    } else {
      const whereEdge = W - M - lw - (lw ? 14 : 0);
      wt = fitText(ctx, r.where, 500, 21, 14, 184);
      whereW = ctx.measureText(wt.text).width;
      // 'on' 이면 점(반지름 4.5 + 간격 12)이 문구 왼쪽에 더 붙는다.
      rightLeft = whereEdge - whereW - (r.cls === 'on' ? 12 + 4.5 : 0);
    }
    const titleX = M + 44 + cw;
    const titleMax = Math.max(120, rightLeft - TITLE_GAP - titleX);
    ctx.fillStyle = r.cls === 'off' ? CARD.DIM : CARD.INK;
    const ft = fitText(ctx, r.title, 600, 30, 18, titleMax);
    const titleW = ctx.measureText(ft.text).width;
    ctx.fillText(ft.text, titleX, mid);
    layout.push({
      i: i + 1, title: r.title, text: ft.text, size: ft.size, truncated: ft.text !== r.title, marks: logos.length,
      titleRight: Math.round((titleX + titleW) * 10) / 10, rightLeft: Math.round(rightLeft * 10) / 10,
      gap: Math.round((rightLeft - (titleX + titleW)) * 10) / 10,
    });

    if (r.cls === 'off') {
      ctx.textAlign = 'right';
      ctx.fillStyle = CARD.DIM;
      ctx.font = fnt(500, 20);
      ctx.fillText(r.veil || '볼 수 없어요', W - M, mid);
    } else {
      let lx = W - M - lw;
      logos.forEach((k, li) => {
        drawLogo(ctx, k, imgs, lx, mid - LS / 2, LS);
        lx += widths[li] + LGAP;
      });
      ctx.textAlign = 'right';
      ctx.fillStyle = r.cls === 'on' ? CARD.INK2 : CARD.REST;
      ctx.font = fnt(500, wt.size);
      ctx.fillText(wt.text, W - M - lw - (lw ? 14 : 0), mid);
      if (r.cls === 'on') {
        ctx.fillStyle = CARD.OK;
        ctx.beginPath();
        ctx.arc(W - M - lw - (lw ? 14 : 0) - whereW - 12, mid, 4.5, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
  });
  const endY = top + Math.min(m.rows.length, 9) * rowH;
  ctx.strokeStyle = CARD.LINE;
  ctx.beginPath();
  ctx.moveTo(M, endY);
  ctx.lineTo(W - M, endY);
  ctx.stroke();

  ctx.fillStyle = CARD.DIM;
  ctx.font = fnt(400, 17);
  ctx.textAlign = 'left';
  ctx.fillText('출처: GenRank.com  ·  OTT 정보: TMDB/JustWatch  ·  This product uses the TMDB API but is not endorsed or certified by TMDB.', M, H - 92);
  ctx.font = fnt(400, 16);
  ctx.fillText('AI가 추천한 순위는 품질·판매 순위가 아니에요', M, H - 54);
  ctx.textAlign = 'right';
  ctx.fillStyle = CARD.MUTED;
  ctx.font = fnt(500, 18);
  ctx.fillText(m.site, W - M, H - 54);

  // v6.1 — 행별 레이아웃 실측값(제목 크기·오른쪽 블록 왼쪽 끝·간격)을 캔버스에 남긴다.
  try {
    canvas.dataset.shareLayout = JSON.stringify(layout);
    canvas.dataset.shareMinGap = String(layout.length ? Math.min(...layout.map((r) => r.gap)) : '');
  } catch (e) {
    /* ignore */
  }
  return layout;
}
