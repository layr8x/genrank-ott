/* v13 — 홈 히어로(내 OTT 해지 영수증)와 부록(판정 근거 44편)이 같은 OTT 선택 상태를 나눠 쓰는 작은 스토어.
   state = {otts, none, demo, sim}
     · otts / none : 사용자가 실제로 고른 OTT (localStorage·?ott= 에 저장되는 값)
     · demo        : 첫 방문 예시 미리보기 — 저장하지 않는다. 아무 칩이나 누르면 false 로 바뀐다.
     · sim         : 「해지해 보기」 시뮬레이션 중인 OTT 키 목록 (실제 선택은 건드리지 않는다) */
import {useSyncExternalStore} from 'react';

export const DEMO_OTTS = ['tving', 'disneyplus'];

let state = {otts: [], none: false, demo: true, sim: [], verdict: null, playTab: null};
const subs = new Set();
const emit = () => {
  subs.forEach((f) => f());
};

export function getState() {
  return state;
}
export function subscribe(fn) {
  subs.add(fn);
  return () => {
    subs.delete(fn);
  };
}
export function initState(s) {
  state = {...state, ...s};
}
export function patchState(patch) {
  state = typeof patch === 'function' ? patch(state) : {...state, ...patch};
  emit();
}
export function useStore() {
  return useSyncExternalStore(subscribe, getState, getState);
}

/* 화면 계산에 쓰는 실제 선택 — 예시 미리보기면 티빙 + 디즈니+ 를 구독 중이라고 가정한다. */
export function effective(st) {
  if (st.demo) return {otts: DEMO_OTTS.slice(), none: false};
  return {otts: st.otts, none: st.none};
}

/* 칩·버튼에서 실제 선택을 바꾸면 예시·시뮬은 끝난다. */
export function select(otts, none = false) {
  patchState({otts, none: !!none, demo: false, sim: []});
}

export function addOttKey(k) {
  patchState((prev) => {
    const cur = effective(prev);
    const otts = cur.none ? [k] : cur.otts.indexOf(k) >= 0 ? cur.otts : [...cur.otts, k];
    return {...prev, otts, none: false, demo: false, sim: []};
  });
}

export function removeOttKey(k) {
  patchState((prev) => {
    const cur = effective(prev);
    return {...prev, otts: cur.otts.filter((x) => x !== k), none: false, demo: false, sim: []};
  });
}

export function toggleSim(key) {
  patchState((prev) => {
    const sim = prev.sim.indexOf(key) >= 0 ? prev.sim.filter((x) => x !== key) : [...prev.sim, key];
    return {...prev, sim};
  });
}

export function resetSim() {
  patchState({sim: []});
}

export function applySim(kept) {
  patchState({otts: kept.slice(), none: false, demo: false, sim: []});
}

/* v17 — 제2막 판결(유죄/무죄). OTT 선택을 바꿔도 판결은 그대로 남는다. */
export function setVerdict(v) {
  patchState({verdict: v === 'guilty' || v === 'innocent' ? v : null});
}

/* v18.0 — 판결 모드에서 「본전 타이머」 탭 열기 요청(무죄 = 본전 회수 모드). */
export function requestPlayTab(tab) {
  patchState({playTab: tab === 'timer' || tab === 'savings' || tab === 'battle' ? tab : null});
}
