/* v17 — 제3막 「내 OTT 7일 TV 편성표」 (scripts/schedule.py 와 같은 규칙·같은 문장·같은 숫자).
   data/dataset.json 의 AI 1위 9편(top1_ids = 9개 분야 1위 순서)을 월~일 저녁 편성으로 옮긴다.
     · 9편 = 월 21:00 · 화 21:00 · 수 21:00 · 목 21:00 · 금 21:00 · 토 21:00 · 토 22:30(2부) · 일 21:00 · 일 22:30(2부)
     · 내가 고른 OTT 중 한 곳에 있으면 「방송」(그 OTT가 채널) · 없으면 「결방」 + 어느 OTT에 있는지 표기
     · 유튜브 무료 작품(pinggyego)은 OTT 편성이 아니라 「결방 · 유튜브 무료」로 정직하게 표기(방송으로 세지 않는다)
   scripts/verify_court.py 가 7개 OTT 2^7 = 128 조합 + 구독 없음 = 129 상태를 Python ↔ JS ↔ naive 로 교차 검산한다. */

export const SCHEDULE_SLOTS = [
  {day: '월', part: '본방송', time: '21:00'},
  {day: '화', part: '본방송', time: '21:00'},
  {day: '수', part: '본방송', time: '21:00'},
  {day: '목', part: '본방송', time: '21:00'},
  {day: '금', part: '본방송', time: '21:00'},
  {day: '토', part: '본방송', time: '21:00'},
  {day: '토', part: '2부', time: '22:30'},
  {day: '일', part: '본방송', time: '21:00'},
  {day: '일', part: '2부', time: '22:30'},
];

export const DAYS = ['월', '화', '수', '목', '금', '토', '일'];

function ottKeysOf(ds) {
  return (ds.otts || []).map((o) => o.key);
}

function nameOf(ds, key) {
  const o = (ds.otts || []).find((x) => x.key === key);
  return o ? o.name : key;
}

/* 「티빙+디즈니+」 처럼 '+' 로 잇되, 앞 이름이 '+' 로 끝나면(디즈니+) 「 · 」로 잇는다 — 「디즈니++넷플릭스」 방지 */
export function joinNames(names) {
  let out = '';
  names.forEach((n, i) => {
    if (i === 0) out = n;
    else out += (String(names[i - 1]).slice(-1) === '+' ? ' · ' : '+') + n;
  });
  return out;
}

function top1Of(ds) {
  const byId = new Map((ds.works || []).map((w) => [w.id, w]));
  return (ds.top1_ids || []).map((id) => byId.get(id)).filter(Boolean);
}

/* 한 조합의 편성 모델. sel = 선택한 OTT 키 배열(순서 무관), none = 구독 없음 */
export function buildSchedule(ds, sel, none = false) {
  const keys = ottKeysOf(ds);
  const picked = none ? [] : Array.from(new Set(sel || [])).filter((k) => keys.indexOf(k) >= 0);
  const top1 = top1Of(ds);

  const items = top1.map((w, i) => {
    const slot = SCHEDULE_SLOTS[i] || {day: DAYS[i % 7], part: '본방송', time: '21:00'};
    const hasKeys = (w.ott_keys || []).filter((k) => keys.indexOf(k) >= 0);
    const channelKey = hasKeys.find((k) => picked.indexOf(k) >= 0) || null;
    const primary = (w.appearances && w.appearances[0]) || w.primary || {};
    return {
      index: i,
      day: slot.day,
      part: slot.part,
      time: slot.time,
      workId: w.id,
      title: w.title,
      year: typeof w.year === 'number' ? w.year : null,
      category: primary.category_label || '',
      poster: w.poster || '',
      genrankUrl: w.genrank_url || '',
      on: !!channelKey,
      channelKey: channelKey,
      channel: channelKey ? nameOf(ds, channelKey) : null,
      has: hasKeys.map((k) => nameOf(ds, k)),
      hasKeys: hasKeys,
      ytFree: !!w.yt_free,
    };
  });

  const total = items.length;
  const airing = items.filter((x) => x.on).length;
  const off = total - airing;
  const n = picked.length;
  const comboLabel = none ? '구독 없음' : n ? joinNames(picked.map((k) => nameOf(ds, k))) : '고른 OTT 없음';

  /* 1탭 「결방 채우기」 — 지금 고른 조합에 OTT 한 곳을 더했을 때 결방이 가장 많이 줄어드는 곳. */
  let fill = null;
  for (const k of keys) {
    if (picked.indexOf(k) >= 0) continue;
    const after = items.filter((x) => x.on || x.hasKeys.indexOf(k) >= 0).length;
    const gain = after - airing;
    if (gain <= 0) continue;
    if (!fill || gain > fill.gain) {
      fill = {
        key: k,
        name: nameOf(ds, k),
        before: airing,
        after: after,
        gain: gain,
        offBefore: off,
        offAfter: total - after,
      };
    }
  }

  const summary = `현재 조합(${comboLabel})으로 이번 주 ${total}편 중 ${airing}편 방송 · ${off}편 결방!`;
  const days = DAYS.map((d) => ({day: d, items: items.filter((x) => x.day === d)}));

  return {
    otts: picked,
    none: !!none,
    comboLabel: comboLabel,
    slots: SCHEDULE_SLOTS.slice(0, Math.min(SCHEDULE_SLOTS.length, total)),
    items: items,
    days: days,
    total: total,
    airing: airing,
    off: off,
    summary: summary,
    fill: fill,
    fillLabel: fill ? `${fill.name} 추가해 결방 채우기` : '',
    fillNote: fill ? `결방 ${fill.offBefore}편 → ${fill.offAfter}편` : '',
  };
}

/* v18.0 G1 — 중복 보유 시 채널이 바뀌는 규칙을 실제 코드 규칙 그대로 1줄 안내 (scripts/schedule.py channel_rule 과 같은 문장). */
export function channelRule(ds, m) {
  const names = {};
  (ds.otts || []).forEach((o) => (names[o.key] = o.name));
  const order = (ds.otts || []).filter((o) => names[o.key]).map((o) => names[o.key]).join(' → ');
  let rule = `중복 보유 시 채널은 OTT 기본 순서(${order})에서 앞선 곳으로 표시돼요.`;
  const ex = (m.items || []).find((it) => (it.hasKeys || []).length >= 2);
  if (ex) {
    const first = ex.hasKeys[0];
    const second = ex.hasKeys[1];
    rule += ` 예: 「${ex.title}」는 ${names[second]}만 고르면 ${names[second]}, ${names[first]}를 더하면 ${names[first]}.`;
  }
  return rule;
}

/* 목록형 OTT 이름 문자열 — 「현재 조합(…)」 밖에서 쓸 때 */
export function comboText(ds, sel, none = false) {
  const keys = ottKeysOf(ds);
  if (none) return '구독 없음';
  const picked = (sel || []).filter((k) => keys.indexOf(k) >= 0);
  return picked.length ? joinNames(picked.map((k) => nameOf(ds, k))).replace(/\+/g, ' + ') : '고른 OTT 없음';
}
