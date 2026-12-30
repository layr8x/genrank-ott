// 공유 이미지 캔버스 (1080×1350) — 브랜드 심볼·워드마크 + 실제 OTT 로고 아이콘까지 그린다.
const CARD = {
  W: 1080, H: 1350,
  BG: '#0D0E10', INK: '#F5F5F4', INK2: '#B4B9C0', MUTED: '#8A8F98', DIM: '#52565E',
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

export function drawLogo(ctx, key, imgs, x, y, size) {
  const img = imgs && imgs[key];
  if (!img) return;
  if (key === 'youtube') {
    const w = size * 1.12, h = (w * 20) / 28.57;
    ctx.drawImage(img, x + (size - w) / 2, y + (size - h) / 2, w, h);
    return;
  }
  ctx.save();
  rr(ctx, x, y, size, size, size * 0.2);
  ctx.clip();
  ctx.drawImage(img, x, y, size, size);
  ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,0.16)';
  ctx.lineWidth = 1;
  rr(ctx, x + 0.5, y + 0.5, size - 1, size - 1, size * 0.2);
  ctx.stroke();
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
    ctx.drawImage(imgs.__mark, M, 70, 36, 36);
  }
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillStyle = CARD.INK;
  ctx.font = fnt(700, 27);
  const w1 = ctx.measureText('1위인데,').width;
  const sp = ctx.measureText(' ').width * 1.15;
  ctx.fillText('1위인데,', M + 46, 89);
  ctx.fillStyle = CARD.INK2;
  ctx.font = fnt(500, 27);
  ctx.fillText('못 봅니다', M + 46 + w1 + sp, 89);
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

  // ── 스코프 줄: 내 OTT: [로고] 이름 ──
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  let sx = M;
  const scopeY = 186;
  if (m.none) {
    drawLogo(ctx, 'youtube', imgs, sx, scopeY - 15, 30);
    sx += 38;
    ctx.fillStyle = CARD.INK2;
    ctx.font = fnt(600, 24);
    ctx.fillText('구독 없음 · YouTube 무료만', sx, scopeY);
    sx += ctx.measureText('구독 없음 · YouTube 무료만').width;
  } else if (!m.scopeKeys.length) {
    ctx.fillStyle = CARD.MUTED;
    ctx.font = fnt(500, 22);
    ctx.fillText('국내 OTT 전체 기준', sx, scopeY);
  } else {
    ctx.fillStyle = CARD.MUTED;
    ctx.font = fnt(500, 22);
    ctx.fillText('내 OTT:', sx, scopeY);
    sx += ctx.measureText('내 OTT:').width + 14;
    m.scopeKeys.forEach((k) => {
      drawLogo(ctx, k, imgs, sx, scopeY - 15, 30);
      sx += 36;
      ctx.fillStyle = CARD.INK;
      ctx.font = fnt(650, 24);
      const nm = m.namesByKey[k] || k;
      ctx.fillText(nm, sx + 4, scopeY);
      sx += ctx.measureText(nm).width + 26;
    });
  }

  // ── 큰 숫자 ──
  ctx.textBaseline = 'alphabetic';
  ctx.textAlign = 'left';
  const bigN = String(m.watch);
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
  ctx.fillText('볼 수 있어요', M + nw + mw + 26, 308);

  ctx.fillStyle = CARD.MUTED;
  ctx.font = fnt(400, 22);
  const parts = [];
  if (m.free) parts.push('YouTube 무료 ' + m.free + '편');
  if (m.miss) parts.push('볼 수 없어요 ' + m.miss + '편');
  parts.push('AI 6곳이 꼽은 1위 ' + m.total + '편');
  ctx.fillText(parts.join('  ·  '), M, 358);

  // ── 9편 리스트 ──
  const top = 410;
  let rowH = Math.floor((H - 170 - top) / Math.max(m.rows.length, 1));
  rowH = Math.min(rowH, 88);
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

    const logos = (r.logos || []).slice(0, 3);
    const LS = 28, LGAP = 4;
    const lw = logos.length ? logos.length * LS + (logos.length - 1) * LGAP : 0;
    const rightReserve = lw ? lw + 14 + 190 : 230;
    const titleX = M + 44 + cw;
    const titleW = W - M - rightReserve - titleX;
    ctx.fillStyle = r.cls === 'off' ? CARD.DIM : CARD.INK;
    const ft = fitText(ctx, r.title, 600, 30, 18, Math.max(titleW, 120));
    ctx.fillText(ft.text, titleX, mid);

    if (r.cls === 'off') {
      ctx.textAlign = 'right';
      ctx.fillStyle = CARD.DIM;
      ctx.font = fnt(500, 20);
      ctx.fillText(r.veil || '볼 수 없음', W - M, mid);
    } else {
      let lx = W - M - lw;
      logos.forEach((k) => {
        drawLogo(ctx, k, imgs, lx, mid - LS / 2, LS);
        lx += LS + LGAP;
      });
      ctx.textAlign = 'right';
      ctx.fillStyle = r.cls === 'on' ? CARD.INK2 : CARD.REST;
      ctx.font = fnt(500, 21);
      const wt = fitText(ctx, r.where, 500, 21, 14, 184);
      ctx.fillText(wt.text, W - M - lw - (lw ? 14 : 0), mid);
      if (r.cls === 'on') {
        ctx.fillStyle = CARD.OK;
        ctx.beginPath();
        ctx.arc(W - M - lw - (lw ? 14 : 0) - ctx.measureText(wt.text).width - 12, mid, 4.5, 0, Math.PI * 2);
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
}
