# 내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터

**v15.0 — 🎮 오늘의 놀이 · 내 기록(⚔️ 10초 배틀 · ⏱ 본전 타이머 · 💰 누적 절약 · 주간 리포트) — 설명 0줄, 톡톡 누르면 내 숫자가 바뀌는 큰 알약 탭 3개.** 첫 화면 감열지 영수증은 그대로 주인공이고, 영수증·파레토/교체 비교 줄 **바로 아래** · 부록 **바로 위**에 `오늘의 놀이 · 내 기록` 이 선다. **① ⚔️ 10초 배틀** — 내 OTT 작품 2편 포스터를 AI 점수·순위 가린 채 나란히 띄우고 끌리는 쪽을 **3번 탭**하면 `AI 6곳과 취향 일치율 67%` + `오늘의 1편`(GenRank 원문 ↗ · `[이거 봤어요]` → ② 본전 타이머 실시간 연동 · `[찜]` · `[한 판 더]`). **② ⏱ 본전 타이머** — `[봤어요]` 1탭이면 이달 편당 단가가 `₩12,500 → ₩6,250 → ₩4,167` 로 뚝 떨어지고 본전 게이지(3/5/10편) · OTT별 본전 현황 · 달이 바뀌면 새 달 기록(이전 달은 요약 히스토리). **③ 💰 누적 절약** — `[해지했어요]` 1탭이면 `지금까지 연 ₩84,000 아꼈어요`(`[취소]` 가능) · 주간 내 기록 리포트(내 찜·시청작 중 이번 주 WoW 순위 변동) · 부록 AI 반전 퀴즈 3문항 → `🔥 1주 연속`. 전부 `data/dataset.json` 실데이터 + `localStorage` 실기록(`gr-ott:battle_v1` · `gr-ott:watchlog_v1` · `gr-ott:savings_v1` · 서버 0 · 가짜 데이터 0 · `localStorage` 차단 시 메모리 폴백 0오류). 첫 화면 폴드 주인공은 영수증 그대로(1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720 통과) · `og:image ?v=14` · `data/`·`.github/` 0줄 변경.

**v14.0(기반) — 🧾 감열지 영수증 하나 + 중복 구독(겹침) 경고 + 교체 비교 1탭(현재 vs 교체 4지표) + OTT별 해지 체크리스트·점검일(v2)·D-day 배지 + 해지 실행 도구(공식 안내 7곳 · 텍스트 복사 · .ics) + 저장 상태·주간 변동 띠 + 원클릭 해지 시뮬레이터 + 127조합 교체 처방·파레토 최적 조합 + 부록 4탭.** 첫 화면은 아이보리 감열지 영수증 한 장뿐이다. 내 OTT를 누르면 **연 낭비액 / 편당 가격 / AI 1위 커버 / 1위 평균 나이 / 1줄 처방 / 교체 처방**, 2곳 이상이면 **중복 구독(겹침) 1줄**(`중복 구독 · 겹침 9편(AI 1위 2편) — 실질 순증 8편`), 머리 띠에 **저장 상태 · 이번 주 내 OTT 변동 · 점검 D-3** 배지가 찍힌다. 영수증 바로 아래 **파레토 최적 조합 6단계**와 **교체 비교** 알약이 같은 줄에 서고(닫힘 높이 0), **교체 비교**를 누르면 **현재 vs 최적 교체**를 연 비용 · 편당 가격 · AI 1위 · 전체 편수 4지표로 나란히 비교한다. 품목의 **「해지해 보기」** → **연 ₩84,000 절약 · 잃는 AI 1위 0편 · 17편 → 17편 (변화 없음)** + **해지 실행 도구**가 자동으로 펼쳐진다 — **OTT별 체크리스트 4**(OTT마다 따로 저장 · `gr-ott:cancel_check_v2`, v13.4 전역 키는 첫 대상 OTT로 1회 마이그레이션 · 확인 n/4) · **OTT별 점검일 저장** · **점검 D-day 배지**(`D-3 · 1월 4일 점검 예정`, 첫 화면 WoW 줄 `점검 D-3` · 도구 머리) · **공식 해지 안내 링크 7곳** · **「이 판정 텍스트로 복사」** · **「캘린더 알림 .ics」**(RFC 5545 · 점검일 09:00 KST · VALARM · 날짜 변경). **1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720** 다섯 해상도 첫 화면 폴드 안에 영수증 전체가 들어온다(390×844 하단 여유 20px · 320×720 영수증 718 ≤ 720 · 알약 줄은 폴드 아래 온전히). GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작.

**▶ 라이브 <https://layr8x.github.io/genrank-ott/>** — GitHub Pages · 로그인 없음 · 서버 0 · 브라우저에서 API 호출 0

## 한눈에 (v15.0)

- **무엇** — GenRank.com 한국어 지수(AI 6곳 1위 9편 · 전체 44편, 2026-53주)와 내 OTT 7곳을 겹쳐 구독 해지·교체 직전에 **월·연 요금 / AI 1위 커버 / 편당 가격 / 연 낭비액 / 1줄 처방 / 교체 처방 / 중복 구독(겹침)** 을 감열지 영수증 한 장에 찍는 정적 웹 서비스. 모든 숫자는 `data/dataset.json` + `web/src/ott_pricing.json` 실측 계산에서만 나온다(가짜 수치 0).
- **아키텍처 1줄** — `data/dataset.json` + `web/src/ott_pricing.json` → (계산 `scripts/receipt.py` ↔ `web/src/receipt.js`, Python↔naive↔Node 삼중 교차검산) → `scripts/build_site.py` 정적 HTML 70쪽 + `web/` React 19·Astryx 번들(`assets/bundle/`) → GitHub Pages.
- **실행 3줄** (복사-붙여넣기):
```bash
python3 -m http.server 8000                                     # http://localhost:8000 — 사이트 자체는 의존성 0, 이 한 줄이면 전체 동작
npm --prefix web run build && python3 scripts/build_site.py     # (Node) React+Astryx 번들 → assets/bundle/ · HTML 70쪽 + og/*.png + sitemap
python3 scripts/verify_play.py && python3 scripts/verify_receipt.py && python3 scripts/audit_v13.py && python3 scripts/audit_v15.py   # 37,416 · 195,829 checks · 0 · Playwright 감사 699/699 · 233/233
```
- **호출하는 GenRank.com API 7경로** (`https://www.genrank.com/api/v2` · 전부 GET · `language=ko` · 빌드 때 Python 만 호출 — 브라우저는 GenRank.com 을 부르지 않는다 · 키 노출 0):

| 경로 | 용도 | 결과가 쓰이는 곳 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주 측정이 `completed` 인지 확인 | `data/snapshots/` `meta.week_start` |
| `GET /models?language=ko&scope=national` | AI 6곳 측정 패널 이름·가중치 | `meta.panel` — 편향 지수 표·히트맵 열 |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 9개 분야 1~5위 + 지난주 순위 | 1위 9편 · 전체 44편 · 내 OTT 변동 · WoW 보드 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 분야별 질문 목록 | 부록 AI 6곳 산출 내역 — 질문 8개 |
| `GET /questions/{slug}/results?language=ko` | 질문별 상위 3편 · 답변 작품 수 | K-드라마 질문 8개 · `/q/` 페이지 |
| `GET /categories/{key}/matrix?language=ko&limit=10` | K-드라마 상위 10편 × AI 6곳 언급 수 | AI 비교 히트맵 · AI 사각지대 진단 · 반전 퀴즈 2 |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 분야 key 확인 | 터미널 출력 전용 |

- **데이터 신선도 · 자동 갱신** — 기준 GenRank.com 2026-53주(2026-12-27 에디션, 방법론 v7.3) · OTT 정보 2026-12-31 확인 · 요금 2027-01-01 확인. `.github/workflows/weekly_refresh.yml`(cron `0 21 * * 0` UTC = **매주 월요일 06:00 KST**)이 새 주를 확인해 스냅샷 → `data/dataset.json` → `scripts/build_site.py` → GitHub Pages 자동 배포. 앱은 `assets/freshness.json` 을 런타임에 확인(실패·느림 → 한국어 안내 + `[다시 시도]`)하고, 확인일이 오늘보다 10일 넘게 지나면 부록 출처 탭에 경고한다(정상이면 숨김).
- **검증 현황** — `verify_receipt.py` **195,829 checks · 0** (129상태 · 해지 시뮬 2,059조합 · 교체·파레토 127조합 · 내 OTT 변동 120상태 · 저장 비교 16,641쌍 · 텍스트 영수증 · .ics RFC 5545 · 겹침 120상태 · 교체 비교 4지표 · D-day 10경계 · OTT별 체크리스트 v2 상태기계 10단계 · 마이그레이션 10케이스 — Python↔naive↔Node(`receipt.js`) 삼중 검산) · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `verify_play.py` **37,416 checks · 0** (v15 배틀 129상태×6시드 · AI 946쌍 · 일치율 1,032조합 · 누적 8세트 · 본전 645상태 · 목록 정렬 · 달 경계 · 절약/퀴즈 연속 6주 · 주간 WoW 16편 · KST 경계 · 메모리 폴백 — Python↔naive↔Node(`play.js`) 삼중 검산) · `audit_v13.py` **699/699** (v13.4~v14.1 회귀 0 — Playwright) · `audit_v15.py` **233/233** (v15 — 5해상도 폴드·넘침 0 · 탭 3 · 배틀 3판 완주 → 이거 봤어요 → 본전 단가 하락 · 해지 → 누적 절약 · 새로고침 영속 · 달 경계 · WoW 변동 · 퀴즈 연속 1→4주·끊김 1 · localStorage 차단 · WCAG AA · 금액 자간 · SSR · 번들 차단) · `data/*.json`·`.github/` 0줄 변경 · 라이브 `HTTP/2 200`(Actions `Deploy GitHub Pages` `53138439918` success · 커밋 `3023e7d`).
- **공식 해지 안내 링크 7곳** (2027-01-01 확인 · `docs/screenshots/v14-link-check.json`) — 넷플릭스 `help.netflix.com/ko/node/407` · 티빙 `www.tving.com/help/notice/137039`(브라우저 자동 접속은 로그인 월로 가지만 curl 200 · 공지 SSR 본문 확인) · 쿠팡플레이 `news.coupang.com/archives/64216/`(Akamai 봇 차단 403 — 앞선 브라우저 확인 200) · 웨이브 `www.wavve.com/customer/faq?faqId=3872` · 디즈니+ `help.disneyplus.com/ko/article/disneyplus-cancel` · 왓챠 `help.watcha.com/hc/ko/articles/31326576396825` · 라프텔 `help.laftel.net/hc/ko/articles/6011133529231`.

| 🎮 v15.0 ⚔️ 10초 배틀 — 포스터 2장 크게 · 1탭 UX (1440) | **배틀 결과 — AI 6곳과 취향 일치율 67% · 오늘의 1편 · [이거 봤어요]** | **⏱ 본전 타이머 — [봤어요] 3편 → ₩4,167 · 목표 달성 100%** |
|---|---|---|
| ![배틀](docs/screenshots/v15-battle-round.png) | ![배틀 결과](docs/screenshots/v15-battle-result.png) | ![본전 타이머](docs/screenshots/v15-breakeven-1440.png) |
| **⏱ 본전 타이머 390×844 — 2편 ₩6,250 · 67%** | **💰 누적 절약 · 주간 내 기록 리포트 · 🔥 1주 연속 (1440)** | **첫 화면 폴드 무회귀 — 1440×900 (영수증 그대로)** |
| ![본전 타이머 390](docs/screenshots/v15-breakeven-390.png) | ![누적 절약](docs/screenshots/v15-savings-1440.png) | ![첫 화면 1440](docs/screenshots/v15-first-1440.png) |
| **첫 화면 폴드 무회귀 — 390×844** | | |
| ![첫 화면 390](docs/screenshots/v15-first-390.png) | | |

> **v15.0 핵심 변화 (2027-01-01 · 커밋 `3023e7d` · Actions `53138439918` success)** — `data/*.json`·`.github/workflows/weekly_refresh.yml` **0줄 변경**. 모든 숫자는 `data/dataset.json` + `web/src/ott_pricing.json` 실측 계산에서만 나온다(가짜 데이터 0). 영수증·파레토/교체 비교 줄 바로 아래, 부록 바로 위에 **슬림 섹션 `오늘의 놀이 · 내 기록`**(`#play`) — 세 개의 큰 알약 탭(높이 48px).
> · **① ⚔️ 10초 배틀** — 내 OTT(선택 OTT 기준 · 없으면 전체 44편 · 2편 미만 OTT는 전체 44편 폴백)에서 시드(주 × 내 OTT)로 섞은 3판 짝(6편 모두 다름)을 **AI 점수·순위 숨긴** 큰 포스터 카드 2장(제목 · 분야 · 연도 · 내 OTT 도트만)으로 띄운다. 상단 한 줄 `AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!` · 진행 점 `○ ○ ○ → ● ○ ○ → ● ● ○ → ● ● ●` · **3번 탭하면 결과 카드**: `AI 6곳과 취향 일치율 67%`(AI 우위 = GenRank 지수(6곳 종합 점수) 높은 쪽 · **점수 동점 판은 분모에서 제외**, 3판 모두 동점이면 `—`) + `오늘의 1편`(가장 많이 이긴 작품 · 동률이면 마지막 선택 · 분야 순위 · 지수 · **실제 `GenRank 원문 ↗` 링크** · `[이거 봤어요]` 1탭 → ② watchlog 즉시 반영 · `[찜]` · `[한 판 더]` → 시드+1 새 조합). 누적 전적은 `gr-ott:battle_v1` `{sets, rounds, matched, comparable, avg, last, favorites}` — 첫 방문(예시)엔 저장하지 않는다.
> · **② ⏱ 본전 타이머** — 내 OTT 작품 17편(선택 없음·구독 없음이면 전체 44편 · 찜 우선 → 이달 봤어요 → 기본 순서) 목록에서 `[봤어요]` 1탭 → 이달 편당 단가 **₩12,500 → ₩6,250 → ₩4,167**(월 구독료 합 ÷ 이번 달 봤어요 편수 · 반올림) · 본전 게이지 `이달 목표 3편 중 2편 · 1편만 더!`(목표 알약 3/5/10편 · 진행률 33/67/100%) · **OTT별 본전 현황**(`티빙 ₩5,500/3편 = ₩1,833` · `디즈니+ ₩7,000/0편`) · 0편이면 `아직 본 작품 없음 · 1편 보면 ₩12,500`. `gr-ott:watchlog_v1` `{month:'YYYY-MM', watched:{id:date}, goal, history}` — **KST 달이 바뀌면 자동으로 새 달 시작**, 이전 달은 `{month, count, goal}` 요약 히스토리(최근 12개)로 보관.
> · **③ 💰 누적 절약 · 주간 리포트** — 현재 선택(또는 영수증 시뮬 중이면 그 해지 대상) OTT마다 `[해지했어요]` 1개 → 실제 월 요금 × 12개월이 즉시 합산 `지금까지 연 ₩84,000 아꼈어요` · 같은 버튼이 `[취소]` 로 바뀌어 되돌리기 · 0원이면 `해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!`. `gr-ott:savings_v1` `{canceled:[{ott,monthly,at}], quizStreak:{lastWeek,count}, weeklyPicks:{week:[ids]}}`. **주간 내 기록 리포트** — 내가 찜(`battle_v1.favorites`)·봤어요(`watchlog_v1.watched`)한 작품(＋기존 `gr-ott:wishlist`·`gr-ott:watched` 읽기) 중 이번 주 WoW 변동이 있으면 `내 찜/시청작 중 N편이 순위 변동!` + 상위 3편(`▲ 지구마불 세계여행 +2` · GenRank 링크), 없으면 `이번 주 찜한 작품 변동 0편 · 매주 월요일 06:00 자동 비교`. **부록 AI 반전 퀴즈** 3문항을 모두 「답 보기」하면 `quizStreak` +1(이어서면 +1 · 끊기면 1부터) → `🔥 4주 연속` 배지 · 아직 안 풀었으면 `이번 주 퀴즈 풀러 가기 →` 1탭 점프(`#quiz`).
> · **검증** — `verify_play.py` **37,416 checks · 0** (Python↔naive↔Node `play.js`) · `verify_receipt.py` 195,829/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` **699/699**(회귀 0 · `og:image ?v=14` 유지) · `audit_v15.py` **233/233** · 라이브 캡처 `docs/screenshots/v15-*.png` 7장 전수 육안 검수.

| 🧾 v14.0 첫 화면 — 겹침 1줄 + 점검 D-3 배지 + [파레토 최적 조합][교체 비교] 알약 (1440×900) | 교체 비교 1탭 — 현재 티빙+디즈니+ vs 교체 넷플릭스 4지표 | 중복 구독 경고 — 넷플릭스+티빙: 겹침 9편(AI 1위 2편) · 실질 순증 8편 |
|---|---|---|
| ![v14.0 홈](docs/screenshots/v14-first-1440.png) | ![교체 비교](docs/screenshots/v14-replace-compare.png) | ![중복 구독](docs/screenshots/v14-overlap-2ott.png) |
| **해지 실행 도구 — OTT별 체크리스트 2/4 · 내 점검일 D-4 · 공식 안내 · 텍스트 · .ics (1440)** | **390×844 — 하단 여유 20px · 두 알약 한 줄** | **320×720 — 영수증 전체가 폴드 안** |
| ![해지 실행 도구](docs/screenshots/v14-action-tools-1440.png) | ![모바일 390×844](docs/screenshots/v14-first-390.png) | ![320×720](docs/screenshots/v14-first-320.png) |
| **모바일 해지 실행 도구 — 확인 2/4 · 내 점검일 D-4 · 각주 외톨이 없음** | **1280×800 — 영수증 + 두 알약 폴드 안** | **1024×768 · 오류 방어(신선도 fetch 실패 → [다시 시도])** |
| ![모바일 도구](docs/screenshots/v14-action-tools-390.png) | ![1280×800](docs/screenshots/v14-first-1280.png) | ![오류 방어](docs/screenshots/v14-error-fallback.png) |
| **부록 주간 탭 「이번 주 한눈에」 — 「7곳 최저 유료」 1줄** | **1024×768 — 첫 화면 폴드 안** | |
| ![주간 한눈에](docs/screenshots/v14-weekly-meta.png) | ![1024×768](docs/screenshots/v14-first-1024.png) | |

> **v14.0 핵심 변화 (2027-01-01 · 커밋 `dc9119f`)** — `data/*.json`·`.github/workflows/weekly_refresh.yml` **0줄 변경**. 모든 숫자는 `data/dataset.json` + `web/src/ott_pricing.json` 실측 계산에서만 나온다(가짜 수치 0).
> · **① 독창성 — 중복 구독(겹침) 1줄** — 2곳 이상 고르면 합계 아래 한 줄: `중복 구독 · 겹침 9편(AI 1위 2편) — 실질 순증 8편`(빨간 배지) / 겹침 0이면 `2곳 합계 · 겹침 0편 — 실질 순증 0편`. 겹침 = 고른 OTT 중 2곳 이상에서 볼 수 있는 작품 수(distinct) · 실질 순증 = 합집합 − 가장 넓은 단일 OTT. `data-rcpt-overlap` 의 `title` 에 합집합·중복 슬롯·단일 최대까지 계산 근거. 예시(티빙+디즈니+) 0편 · 넷플릭스+티빙 9편(슬롯 9)·AI 1위 2편·순증 8편 · 3곳 이상은 중복 슬롯과 구분해 표기. 해지 시뮬 중엔 숨김.
> · **② 독창성·데이터 새 쓰임 — 교체 비교 1탭** — 파레토 알약 옆 같은 줄에 `교체 비교 · 현재 vs 넷플릭스` 알약(닫힘 높이 변화 0 · 390/320 에서는 짧은 라벨). 누르면 알약 줄 전체 폭으로 펼쳐져 **현재(티빙+디즈니+) → 교체(넷플릭스)** 를 `연 비용 ₩150,000 → ₩84,000 −₩66,000 · 편당 가격 ₩735 → ₩280 −₩455 · AI 1위 3/9 → 7/9 +4편 · 전체 편수 17/44 → 25/44 +8편` 4지표로 나란히 비교. 값·증감·개선/동일/악화 표시는 전부 `computeSwap` 실측에서만 나오고 `verify_receipt.py` 가 120상태 전수 독립 재계산(naive)과 교차검산. 교체 처방이 없는 상태(파레토 최적·구독 없음·빈 상태)엔 알약 없음.
> · **③ 사용자와 문제 — OTT별 체크리스트 · OTT별 점검일 · 점검 D-day 배지** — `localStorage gr-ott:cancel_check_v2` = `{version:2, otts:{<OTT>:{checks:{…}, date:'YYYY-MM-DD'}}}`. v13.4 전역 키(`gr-ott:cancel_check`)는 첫 대상 OTT 로 **1회 마이그레이션**(원본 보존 · v2 가 있으면 덮어쓰지 않음). 대상이 2곳 이상이면 도구 머리에 **OTT별 알약**(넷플릭스/티빙 …)으로 체크·점검일을 따로 관리. 점검일 입력은 바꾸는 즉시 그 OTT 의 점검일로 저장되고 **D-day 배지**가 첫 화면 WoW 줄(`↻ 매주 월요일 06:00 자동 갱신 · 점검 D-3`)과 도구 머리(`내 점검일 D-4 · 1월 5일 점검 예정 · (화) 09:00 KST`)에 뜬다 — 저장 전에는 다음 월요일 기본 점검일(`다음 점검일 D-3`). 「이번 주 내 OTT 변동」 + 「매주 월요일 06:00 자동 갱신」 + 「점검 D-3」 이 첫 화면 한 줄에 이어진다.
> · **④ 디자인과 만듦새 — 「울려요」 외톨이 줄바꿈 제거 · 5해상도 폴드 · 첫 화면 전체 WCAG AA** — 도구 각주를 다시 써서 1440 1줄 · 390/320 균형 2줄(마지막 줄 ≥ 박스 32% · `text-wrap: pretty`). 겹침 1줄·D-day 배지·교체 비교가 들어간 만큼 세로 여백을 해상도별로 조여 **1440×900**(영수증 847 · 알약 884 ≤ 900) · **1280×800**(731 · 764) · **1024×768**(726 · 759) · **390×844**(788 · 824 · 하단 여유 **20px**) · **320×720**(영수증 718 ≤ 720 · 알약 줄은 폴드 아래 온전히). 첫 화면 전체(영수증 + 겹침 + 비교 패널 + 도구) WCAG AA 대비 0건 미달 · 금액·숫자 자간 양수 · `:focus-visible` outline(교체 비교 알약 · OTT별 알약).
> · **⑤ 안정성 — 오류·오프라인·저장 차단 폴백 감사** — localStorage 차단(프라이빗 모드, SecurityError)에서도 첫 화면·선택·계산·도구 체크가 메모리로 동작(오류 경계 0) · `assets/freshness.json` fetch 실패 → `최신 확인에 실패했어요 — 미리 담아 둔 데이터(2026-12-31 확인)으로 계속 볼 수 있어요.` + `[다시 시도]` → 정상 확인 · 오프라인에서도 선택·계산 동작 · JS 번들 차단(오프라인 첫 로드)에서도 SSR 첫 화면 그대로 · `window.__GR_TODAY__` 로 기준일 +10일 초과 시에만 `데이터가 20일 지났어요` 경고(정상이면 숨김) · GenRank 링크 86/86 HTTP 200 · JSON-LD(ItemList) · robots · sitemap 70 · h1 1개 · 시맨틱.
> · **검증** — `verify_receipt.py` **195,829 checks · 0** · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` **695/695** (v13.4 551 유지 + v14 144) · `docs/screenshots/v14-*.png` 라이브 캡처 11장 전수 육안 검수.
> · **v13.4 유지(회귀 0)** — 해지 실행 도구(체크리스트 4 · 공식 링크 7곳 · 텍스트 영수증 · .ics RFC 5545 · 시뮬 자동 펼침) · 예시 문구 「예시 조합 티빙+디즈니+ · 내 OTT를 고르면 자동 저장」 · 「7곳 최저 유료」 1줄 · v13.3 지구마불 행 강조·전체 변동 목록 16편 · 모바일 자동 갱신 상시 · 부록 4탭 아이보리 톤 · 금액 자간 양수 · 저장 상태·비교 띠 · 원클릭 해지 시뮬레이터 · 127조합 교체 처방 · 파레토 6단계 · 정적 HTML 70쪽 · `GenRank 원문 ↗` 딥링크.

## 사용한 GenRank.com API 경로 (실제 코드 `scripts/fetch_genrank.py` 기준)

베이스 URL **`https://www.genrank.com/api/v2`** — 전부 `GET`, `language=ko`. 호출은 빌드할 때 Python으로만 하고 브라우저는 GenRank.com을 부르지 않는다(키 노출 0). 수집 주기: **매주 월요일 06:00 KST** — `.github/workflows/weekly_refresh.yml`(`cron: "0 21 * * 0"` UTC)이 `/runs`로 새 주를 확인하고 아래 경로를 다시 읽어 `data/snapshots/` → `data/dataset.json` → `scripts/build_site.py` → GitHub Pages 자동 배포.

| 메서드 · 경로 | 용도 | 결과가 쓰이는 곳 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주 측정이 `completed` 인지 확인 | `data/snapshots/2026-12-27.json` `meta.week_start` |
| `GET /models?language=ko&scope=national` | AI 6곳 측정 패널 이름·가중치 | `meta.panel` — 편향 지수 표·히트맵 열 |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 9개 분야 1~5위 + 지난주 순위(`previous_rank`) | 홈 1위 9편(부록 ①) · 전체 44편 · **영수증 「이번 주 내 OTT 변동」** · **부록 ③ WoW 급변 보드** · 분야·OTT·작품 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 분야별 질문 목록 | 부록 ② AI 6곳 산출 내역 — 질문 8개 보드 |
| `GET /questions/{slug}/results?language=ko` | 질문별 상위 3편 · 답변에 나온 작품 수 | K-드라마 질문 8개 · `/q/` 페이지 |
| `GET /categories/{key}/matrix?language=ko&limit=10` | K-드라마 상위 10편 × AI 6곳 언급 수 | 부록 ② AI 비교 히트맵 · AI 사각지대 진단 · **부록 ③ 반전 퀴즈 2 (티빙 75% vs 25%)** |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 분야 key 확인 | 터미널 출력 전용 |

`{key}` 9개 — `content-tv-kdramas` · `content-tv-drama` · `content-tv-comedy` · `content-tv-jdramas` · `content-tv-anime` · `content-tv-reality` · `content-tv-talk` · `content-tv-docseries` · `content-tv-variety`. 근거 원문 링크: `https://www.genrank.com/ko-kr/c/{key}` · `https://www.genrank.com/ko-kr/e/{slug}`.

## 로컬에서 실행 (복사-붙여넣기)

```bash
git clone https://github.com/layr8x/genrank-ott.git && cd genrank-ott
python3 -m http.server 8000          # http://localhost:8000 — 사이트 자체는 의존성 0, 이 한 줄이면 전체 동작
npm --prefix web run build           # (Node) React+Astryx 번들 → assets/bundle/
python3 scripts/build_site.py        # dataset.json → HTML 70쪽 + og/*.png + sitemap
python3 scripts/verify_receipt.py    # 195,829 checks · 0 — 영수증 129상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + 내 OTT 변동 129상태 + 저장 비교 16,641쌍 + 텍스트 영수증 128상태 + .ics RFC 5545 + 겹침 120상태 + 교체 비교 4지표 + D-day 10경계 + OTT별 체크리스트 v2 상태기계 10단계 + v1 마이그레이션 10케이스 — naive·Node(receipt.js) 삼중 검산
python3 scripts/verify_insights.py   # 57 checks · 0 — AI 사각지대 진단 수치 독립 재계산
python3 scripts/verify_viral.py      # 61 checks · 0 — 반전 퀴즈 3문항·WoW 실측값·전체 변동 목록 16편 Python↔JS 교차검산
python3 scripts/verify_play.py       # 37,416 checks · 0 — v15 오늘의 놀이(배틀 129상태×6시드 · AI 946쌍 · 일치율 1,032조합 · 누적 8세트 · 본전 645상태 · 목록 정렬 · 달 경계 · 절약/퀴즈 연속 6주 · 주간 WoW 16편 · KST 경계 · 메모리 폴백) — naive·Node(play.js) 삼중 검산
python3 scripts/audit_v13.py         # 699/699 — v14.1 OG ?v=14 회귀 0 (겹침 1줄 · 교체 비교 1탭 · OTT별 체크리스트/점검일/D-day · localStorage 차단 · fetch 실패/오프라인/번들 차단/신선도 경고 · WCAG AA · focus-visible · 5해상도 폴드 · GenRank 링크/SEO/JSON-LD) (playwright)
python3 scripts/audit_v15.py         # 233/233 — v15 오늘의 놀이(5해상도 폴드·넘침 0 · 탭 3 · 배틀 3판 완주 → 이거 봤어요 → 본전 단가 · 해지 → 누적 절약 · 새로고침 영속 · 달 경계 · WoW 변동 · 퀴즈 연속 · localStorage 차단 · WCAG AA · 금액 자간 · SSR · 번들 차단) (playwright)
python3 scripts/capture_v15.py       # docs/screenshots/v15-*.png 7장 캡처 (실클릭)
python3 scripts/measure_amounts.py --tag after  # 금액 자간 실측표 + 200% 확대 크롭
export GENRANK_API_KEY=grk_...       # 새 주 수집은 키가 있을 때만(한도 10회/분·100회/일): https://www.genrank.com/api-key
python3 scripts/fetch_genrank.py && python3 scripts/fetch_tmdb.py   # 일요일 KST는 거부, --force 로만
curl -sI https://layr8x.github.io/genrank-ott/ | head -1   # 배포 확인 → HTTP/2 200
```

의존성: 사이트 0(React/Astryx 번들은 `assets/bundle/`에 커밋) · 빌드 `pillow` · 자동 감사(선택) `playwright` · React 빌드 `web/`(`npm run build` → `assets/bundle/`).

## 다시 찾아오는 이유

- **매일 10초, 오늘의 놀이 3종 (v15)** — ⚔️ **10초 배틀**(포스터 2장 중 3번 탭 → AI 6곳과 취향 일치율 · 오늘의 1편 · 찜) · ⏱ **본전 타이머**(`[봤어요]` 1탭 → 이달 편당 단가 하락 · 본전 게이지) · 💰 **누적 절약 · 주간 리포트**(`[해지했어요]` → 연 절약 합산 · 내 찜·시청작 WoW 변동 · 퀴즈 연속 주차). 전부 `localStorage`(`gr-ott:battle_v1` · `gr-ott:watchlog_v1` · `gr-ott:savings_v1`)에 남아 다시 열어도 이어지고, 서버·가짜 데이터 없이 `data/dataset.json` 실측만 쓴다.
- **내 선택과 지난 판정이 이 기기에 남는다** — `localStorage` `gr-ott:otts`(고른 OTT 조합) · **`gr-ott:last_receipt`(직전 저장 시점의 월 요금·연 낭비액·커버 수·요약 스냅샷)** · `gr-ott:watched`(봤어요) · `gr-ott:wishlist`(찜) · **`gr-ott:cancel_check_v2`(OTT별 해지 전 확인 체크리스트 + OTT별 점검일 — 해지 실행 도구 · v13.4 `gr-ott:cancel_check` 는 첫 대상 OTT 로 1회 마이그레이션)**. 저장한 점검일은 첫 화면 **점검 D-day 배지**(`점검 D-3`)와 도구 머리(`내 점검일 D-4 · 1월 5일 점검 예정`)로 남아, 앱을 닫았다 다시 열어도 해지 진행 상황과 남은 날이 그대로 보인다. 다시 열면 영수증이 그대로 복원되고 머리 띠에 **`✓ 이 브라우저에 저장됨 · 지난번과 같은 판정 — 연 ₩0 최적 · 17편`** 이 뜬다. 조합을 바꾸면 같은 띠가 **`지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적`** 처럼 바로 비교해 준다. 조합은 주소에도 남는다(`?ott=tving,netflix`) — 「이 판정 링크 복사」로 같은 판정을 그대로 보낼 수 있다.
- **매주 월요일 06:00 KST, 새 주로 바뀐다** — GenRank 한국어 지수는 일요일 00:00 KST에 새 주가 시작된다. `weekly_refresh.yml`이 새 주 순위·질문·6곳 언급 수를 다시 읽어 1위 9편·**영수증 「이번 주 내 OTT 변동」**(내 OTT에서 지난주 대비 순위가 바뀐 작품 수·대표 이동)·**WoW 급변 보드**·`02 AI 6곳 산출 내역`·히트맵·영수증의 커버 편수를 다시 계산하고 GitHub Pages에 자동 배포한다(지금은 2026-53주, 2026-12-27 에디션). 변동이 없으면 영수증 띠가 「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」으로 정직하게 알려 준다.

**출처: GenRank.com** — 한국어 지수 2026-53주(에디션 2026-12-27, 방법론 v7.3). OTT 제공 정보·포스터: TMDB API / JustWatch(2026-12-31 국내 KR 확인) · OTT 요금: 각 사 공식 요금 안내(2027-01-01 확인, 아래 v11 표) · *This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.*

---

<details><summary>문서·캡처 아카이브 (v4~v8 라이브 캡처 · 브랜드 검수 시트 · 제출 문안)</summary>

- 스크린샷: [`docs/screenshots/`](docs/screenshots) — **v7.1 라이브 캡처**(`v71-live-desktop.png` · `v71-live-all44.png` · `v71-live-taste.png` · `v71-live-data.png` · `v71-live-mobile.png`, GitHub Pages HTTP 200 · JS 오류 0 · 1440/390/360/320 가로 넘침 0) · **v7 라이브 캡처**(`v7-live-desktop.png` · `v7-live-disney.png` · `v7-live-category-heat.png` · `v7-live-drawer.png` · `v7-live-mobile.png`, GitHub Pages HTTP 200 · JS 오류 0 · 1440·390 가로 넘침 0) · **v6.4 라이브 캡처**(`v64-live-desktop.png` · `v64-live-disney.png` · `v64-live-category-heat.png` · `v64-live-drawer.png` · `v64-live-mobile.png`, GitHub Pages HTTP 200 · JS 오류 0 · 1440·390 가로 넘침 0) · **v6.3 라이브 캡처**(`v63-live-desktop.png` · `v63-live-disney.png` · `v63-live-category-heat.png` · `v63-live-drawer.png` · `v63-live-mobile.png`) · **v6.2 라이브 캡처**(`v62-live-desktop.png` · `v62-live-disney.png` · `v62-live-taste.png` · `v62-live-category-heat.png` · `v62-live-share-card.png` · `v62-live-mobile.png`) · **v6 라이브 캡처**(`v6-live-desktop.png` · `v6-live-netflix.png` · `v6-live-search.png` · `v6-live-all44.png` · `v6-live-mobile.png` · `v6-live-mobile-netflix.png` · `v6-live-drawer.png` · `v6-live-work.png` · `v6-live-share-card.png`) · **v6 감사 캡처 42장**(1440×900 홈·빠른 필터 무료/빈 상태·검색·HoverCard·Popover·드로어·넷플릭스·디즈니+·구독 없음·전체 44편·하나 더 고르면·공유·Toast·AI 6곳의 선택·질문·데이터 / 1280×800 홈·하나 더 고르면·작품·카테고리·OTT별·404·질문 2종 / 390×844 홈·검색·넷플릭스·BottomSheet·전체 44편·표심·데이터·카테고리·작품) + 내려받은 공유 PNG + 200% 크롭(`40-brand-200pct.png` · `41-ott-filter-200pct.png` · `42-row-avail-200pct.png`) + `audit-report.json` · v5/v4 라이브 캡처(v5-live-*.png · v4-live-*.png) 보존

- 브랜드 검수 시트: [`docs/brand/brand-audit-sheet.png`](docs/brand/brand-audit-sheet.png) — 심볼을 16px · 28px · 200% 확대 · 앱 아이콘 · 탭 컨텍스트로 한 장에 비교

- 제출 문안: [`SUBMISSION_COPY.md`](SUBMISSION_COPY.md) · 영상 트랙 대본: [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md) · 시연 영상 스토리보드: [`DEMO_VIDEO_STORYBOARD.md`](DEMO_VIDEO_STORYBOARD.md)

</details>

## v11 — 🧾 구독 영수증 · 손해 계산기 (2027-01-01)

> 「1위 목록을 OTT 조건으로 거르는 순위 화면」에서 한 단계 더 — **내가 쓰는 OTT 조합의 이달 구독료가 손해인지 영수증 한 장으로 바로 판정**한다. `data/*.json`·`.github/workflows/weekly_refresh.yml` 0줄 변경, 새 계산은 `web/src/receipt.js` · `scripts/receipt.py`(같은 규칙) · `web/src/ott_pricing.json`(요금 원본).

### 영수증이 세는 것 (전부 `data/dataset.json` + `web/src/ott_pricing.json` 에서 계산)
- **품목별 내역** — 선택한 OTT마다 `요금제 · 월 요금(최저 유료) · AI 1위 9편 중 몇 편 · 전체 44편 중 몇 편`. AI 1위 0편이면 빨간 **낭비 경고** 스탬프.
- **합계** — 월 총액 / 연 총액(월 × 12).
- **AI 1위 9편 커버** — 내 OTT로 볼 수 있는 1위 `X / 9` · 못 봄 `Z` · 유튜브 무료 `Y`.
- **편당 구독료** — 월 총액 ÷ 내 OTT로 볼 수 있는 전체 44편 수(반올림). 볼 수 있는 편이 0이면 `∞ · 전액 낭비`.
- **고전 착시 진단** — 내 OTT에서 볼 수 있는 1위작 평균 연식(2026년 기준) · 2020년 이후 신작 편수.
- **1줄 처방** — AI 1위 0편인 OTT가 있으면 `○○는 AI 추천 0편 — 해지하면 연 ₩XX,XXX 절약`, 없으면 `가성비 1위 OTT 하나만으로 전체 44편 중 N편(XX.X%) 커버 · 가장 가성비 좋음`.

### 요금 기준 — 2027-01-01 확인 · 최저 유료 요금제 · 웹 월간 결제 · 부가세 포함

| OTT | 요금제 | 월 요금 | 출처 (확인일) |
|---|---|---|---|
| 넷플릭스 | 광고형 스탠다드 | ₩7,000 | [넷플릭스 고객센터 멤버십·요금](https://help.netflix.com/ko/node/24926) (2026-12-30) |
| 티빙 | 광고형 스탠다드 | ₩5,500 | [TVING 이용권](https://www.tving.com/bill/subscription/plan) (2027-01-01) |
| 쿠팡플레이 | 와우 멤버십 | ₩7,890 | [쿠팡 뉴스룸 와우 멤버십](https://news.coupang.com/archives/38866/) (2026-12-30) — 쿠팡 일반 회원은 광고 포함 0원 |
| 웨이브 | 광고형 스탠다드 | ₩5,500 | [웨이브 이용권](https://www.wavve.com/voucher) (2026-12-25) |
| 디즈니+ | 광고형 스탠다드 | ₩7,000 | [Disney+ 코리아](https://www.disneyplus.com/en-kr) · [멤버십 정책 변경 안내(2026-10-30)](https://www.disney.co.kr/notice/update-20261030) (2027-01-01) |
| 왓챠 | 베이직 | ₩7,900 | [왓챠 고객센터 구독권](https://help.watcha.com/hc/ko/articles/12820787376409) (2026-12-07) |
| 라프텔 | 베이직 | ₩9,900 | [라프텔 고객센터 멤버십 구독 및 요금](https://help.laftel.net/hc/ko/articles/6011122310671) (2027-01-01) |

티빙·웨이브는 2026-12-31 공정위 요금 유지 의무가 끝나 2027년 인상 가능성이 있으나, 2027-01-01 현재 공식 인상 발표가 없어 현행 요금을 쓴다(영수증 하단 각주에도 명시). 왓챠·라프텔은 웹 결제 기준이다(앱 인앱 결제는 더 비쌈).

### v11 검증 (2027-01-01)
- `scripts/verify_receipt.py` — **4553 checks · discrepancies 0**: 129개 상태(OTT 7곳 선택 조합 127 + 미선택 + 구독 없음)를 ① `receipt.py` ② 독립 naive 구현 ③ Node `web/src/receipt.js` 로 삼중 계산해 월·연·커버·편당·연식·처방 오차 0원/0편. 대표 4조합:
  - 디즈니+: ₩7,000/월 · ₩84,000/년 · AI 1위 0/9 (무료 1) · 못 봄 8 · 0/44 · 편당 ∞ · `디즈니+는 AI 추천 0편 — 해지하면 연 ₩84,000 절약`
  - 넷플릭스: ₩7,000/월 · ₩84,000/년 · AI 1위 7/9 (무료 1) · 못 봄 1 · 25/44(56.8%) · 편당 ₩280 · `넷플릭스 하나만으로 전체 44편 중 25편(56.8%) 커버 · 가장 가성비 좋음`
  - 넷플릭스+티빙: ₩12,500/월 · ₩150,000/년 · AI 1위 8/9 (무료 1) · 못 봄 0 · 33/44(75%) · 편당 ₩379
  - 전체 7개: ₩50,690/월 · ₩608,280/년 · AI 1위 8/9 (무료 1) · 못 봄 0 · 36/44(81.8%) · 편당 ₩1,408 · `디즈니+·라프텔은 AI 추천 0편 — 해지하면 연 ₩202,800 절약`
- `scripts/audit_v11.py` — **172/172 checks**: 6해상도(320/360/390/768/1024/1440) 가로 넘침 0px · JS 오류 0 · 실패 요청 0 · 영수증 DOM 수치와 `receipt.py` 일치(7개 상태) · 예시 버튼·칩 토글·`?ott=`·`localStorage`·링크 복사 · 390×844 첫 화면에 영수증 통째로 · 48px 접힘 바 · 01~04 섹션·드로어(GenRank 원문)·봤어요/찜 유지 · 사진 저장/공유 PNG 0건 · 라프텔 표기 오타 0건. 결과: `docs/screenshots/audit-v11-report.json`.
- `scripts/verify_insights.py` — 57 checks · discrepancies 0 (v9 수치 불변).
- `data/*.json`·`.github/` — 0줄 변경(MD5 작업 전/후 동일).
- 화면 캡처(`docs/screenshots/`): `home-desktop.png` · `receipt-disney-waste.png` · `receipt-tving-disney.png` · `receipt-all7.png` · `receipt-empty.png` · `mobile-receipt.png` · `mobile-collapsed.png` · `ai-blindspot.png`(1440×1447) · `ai-blindspot-time.png` · `ai-blindspot-gap.png`.

## v10 — README 최상단 보강 · 실제 화면 캡처 Git 포함 · 60초 시연 영상 (2026-12-31)

> v9 심사 피드백(안정성 "README에서 실행 방법과 호출하는 API 주소를 찾을 수 없음" · 디자인 "확인 가능한 화면에 새 분석 결과가 없음" · 사용자와 문제 "다시 올 이유가 확인되지 않음")을 해소한 문서·영상 보강. **데이터(`data/`)·`.github/` 0줄 변경**, 사이트 코드 변경 0 — 이미 배포된 v9 라이브를 그대로 화면 자료로 쓴다.

- **README 최상단**: 라이브 링크 · 여는 순간("새 OTT 결제 직전 30초") · 실제 화면 미리보기 4장 + 3장 · 실제 코드 기준 GenRank.com API 경로 표 · 로컬 실행 명령어 · 다시 찾아오는 이유(`localStorage` 3키 + 매주 자동 갱신) · `출처: GenRank.com`.
- **실제 화면 캡처 — Git 추적(`docs/screenshots/`)**: `home-desktop.png`(1440×900) · `ai-blindspot.png`(1440×1447, `03 AI 사각지대 진단` 전체) · `ai-blindspot-time.png`(1440×940) · `ai-blindspot-gap.png`(1440×1025) · `disney-alt.png`(1440×900, 디즈니+만 → 0/9 · 못 봄 8) · `drawer-alt.png`(1440×900, 대안 추천 + `GenRank 원문 ↗` + `검색 열기 ↗`) · `mobile-collapsed.png`(390×844 @2x, 접힌 필터 바 48px). 라이브 페이지에서 Playwright로 새로 촬영 · JS 오류 0 · 가로 넘침 0px.
- **v9에서 화면에 올라간 것(이미 배포됨)**: `03 AI 사각지대 진단` — ① OTT 편향 지수(24칸: AI 6곳 × OTT 4곳, 분모는 국내 OTT 확인 K-드라마 상위 5편에 대한 그 AI의 언급 수) ② 시간 왜곡(44편 평균 12.0년 · 코미디 시리즈 27.6년 ↔ 리얼리티 TV 5.6년) ③ 표심 격차(6곳 만장일치 7/10 · 「비밀의 숲」 Gemini 10회 vs 네이버 AI탭 0회 · 「슈츠」 204위→2위) + 카드·분야·질문·표마다 `GenRank 원문 ↗` · ErrorBoundary·빈 상태·데이터 신선도. 자동 감사 359/359 · `verify_insights.py` 57 checks · `verify_genrank_links.py` 86/86 HTTP 200.
- **60초 시연 영상 v10**: `docs/demo/genrank_v10_demo_1080p.mp4` — 1920×1080 · 30fps · H.264 High · 59.5초 · 11.8MB. 실제 라이브 화면을 CDP로 녹화하고 자막은 화면 아래 132px 전용 밴드에만 배치해 **섹션 제목·수치를 가리지 않는다**(v8의 하단 스크림 겹침 해소). `03 AI 사각지대 진단` 14초(편향 지수 표 + 5편 각주 → 시간 왜곡 → 표심 격차) · 드로어 `GenRank 원문 ↗`·`검색 열기 ↗` · 모바일 48px 접힘/펼침 · 마무리 카드(매주 자동 갱신). 12프레임 컨택트 시트 `docs/demo/_demo_v10_contact.jpg`. YouTube 전체 공개 업로드는 사용자 승인 후 별도 진행.
- **제출 문안**: `SUBMISSION_COPY.md` · `docs/demo/_form_desc.txt` · `docs/demo/_form_tools.txt` 최신화.

## v8 — 서비스명 전면 교체·유저 가치 4종 승격·모바일 05 여백 보정 (2026-12-31)

> 서비스 이름을 **`AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?`**(상단 바 **`내 OTT에 있나?`**)로 바꾸고, 유저 가치 4건 — **① `봤어요`/`찜` 1탭 로컬 체크**, **② `못 봄` 작품의 「내 OTT에서 대신 볼 작품」 자동 추천**, **③ `최근작(2020~)` 필터 + `오늘 뭐 보지?` 1편 뽑기**, **④ `검색 열기 ↗` 정직 표기** — 을 더하고, 모바일 390 `05 강철의 연금술사: BROTHERHOOD` 제목·부제가 우하단 `↗` 원 버튼과 닿던 여백을 고쳤다. 감사 **320/320** · `data/`·`.github/` 0줄 · `og/*.png` 무변경 · 라이브 캡처 `v8-live-desktop.png` · `v8-live-mobile-collapsed.png` · `v8-live-drawer-alt.png` · `v8-live-recent-watched.png`.

- **서비스명 전면 교체**: 홈 H1·`<title>`·`og:title`·`og:site_name`·description·푸터(전체 이름)·서브페이지 69쪽 제목(끝에 `· 내 OTT에 있나?`)·404·파비콘 타이틀·X 공유 문구·`README.md`·`SUBMISSION_COPY.md`. 상단 내비 바 워드마크는 `내 OTT에 있나?`(열린 뷰파인더 심볼 유지, `aria-label="AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나? 홈"`). 옛 문구(`2편은 국내 OTT 어디에도`)·`1위인데`·`바로보기`는 전 71쪽 마크업에서 0건(내장 dataset JSON 은 `data/` 무변경 원칙상 그대로).
- **① `봤어요` / `찜` (로그인 0 · `localStorage` `gr-ott:watched` · `gr-ott:wishlist`)**: 드로어·바텀시트 판정 줄 아래 컴팩트 2버튼(봤어요 = 아이보리 · 찜 = 앰버 Active, `aria-pressed`). 홈 3×3 카드 우상단에 절제된 `✓ 봤음` 체크 + 은은한 감쇠(opacity .78 · grayscale 아님 — `못 봄` .28 보다 가볍게) · 앰버 `찜` 마크. 빠른 필터에 **`안 본 것`**, **`찜`** 추가(개수 실시간 연동: 봤어요 1편 → `안 본 것 (8)` · `찜 (1)`). `전체 44편` 각 행에도 `봤음`/`찜` 플래그 + 데스크톱 원탭 토글(`봤어요`·`찜`), 재방문(reload) 시 `localStorage` 복원.
- **② `못 봄` 대안 추천**: 현재 OTT 조합에서 작품이 `못 봄`이면 드로어/바텀시트에 「내 OTT에서 대신 볼 작품」 1~2편(실제 포스터 썸네일 · 제목 · 제공 OTT · `보기 →` 클릭 시 같은 드로어가 그 작품으로 전환). 같은 분야(상위 카테고리) 우선, 없으면 전체 44편 상위작에서 정직하게 대체 + `같은 분야에 없어 전체 상위작에서 골랐어요` 1줄. 검증: `디즈니+` → 갯마을 차차차(못 봄) → `핑계고 · 살롱드립`(유튜브 무료, 대체 안내) · `넷플릭스` → 강철의 연금술사(못 봄) → 같은 분야 애니 `진격의 거인 · 스파이×가족`.
- **③ `최근작(2020~)` 토글 + `오늘 뭐 보지?`**: 빠른 필터에 `최근작(2020~)` 독립 토글(`year >= 2020` 실측 — 홈 1위 9편 중 3편: 갯마을 차차차·나는 SOLO·핑계고, 전체 44편 중 16편), 켜면 홈 9편·`전체 44편`·빠른 필터 카운트가 모두 즉시 줄어든다. 카드 헤더 우측 `오늘 뭐 보지?`(모바일 44px) → 현재 OTT 조합으로 볼 수 있거나 무료인 작품 중 `봤어요`를 뺀 1편을 랜덤으로 골라 드로어/바텀시트를 바로 연다. 뽑기로 열렸을 때만 `다시 뽑기` 표시, 모두 이미 봤으면 `안 본 작품을 다 보셨네요! 전체에서 뽑았어요` 토스트 후 볼 수 있는 전체에서 뽑는다.
- **④ `검색 열기 ↗` 정직 표기**: `availability.json` 제공처 69건 모두 작품 직통 URL 이 없어(플랫폼 공식 검색 화면) 카드·44편 행의 `바로보기 ↗` 를 **`검색 열기 ↗`** 로, 드로어 버튼은 **`넷플릭스 검색 ↗` · `티빙 검색 ↗` · `유튜브 검색 ↗`** 로 표기(직통 URL 이 있으면 그대로 `바로보기`). 모바일 원형 `↗` 버튼은 `aria-label="넷플릭스에서 검색 열기"` 로 반영, 출처 Q2 와 드로어 푸터에 *"플랫폼 직통 재생 URL 대신 공식 검색 화면을 열어요"* 1줄 명시. `바로보기` 텍스트 전 페이지 0건.
- **모바일 390 여백 보정**: 카드 정보 블록 오른쪽 패딩 **58px**(원 버튼 44px + 여백 ≥10px) + 제목 `text-overflow: ellipsis` → `05 강철의 연금술사: BROTHERHOOD` 제목·부제 우측 경계와 `↗` 원 버튼 좌측 간격 **10px(≥8px)** 실측(9장 전부 10px). 모바일 빠른 필터는 2열 × 3행(44px) + `최근작(2020~)` 전폭 44px 토글, 320/360/390 가로 넘침 0px, 기본 접힘 바 48px 유지.
- **드로어 inert 버그 수리**: Astryx Drawer/BottomSheet 를 `createPortal(document.body)`로 옮겨 v7.2.1까지 배경 `main.inert` 에 함께 걸려 드로어 내부 버튼이 클릭 불가였던 문제를 고쳤다(배경 inert 유지 · 닫기 버튼·링크 정상 클릭).
- **검증**: `scripts/screenshot_audit.py` **320/320** — v8 신규 45항목(서비스명 SSR/타이틀/상단 바/푸터, 옛 문구·`바로보기` 0건, 봤어요/찜 토글·localStorage 저장·재방문 복원·카운트 연동·카드 감쇠, 44편 행 플래그·원탭, 최근작(2020~) 토글 정확도 홈/44편, 오늘 뭐 보지?·다시 뽑기·이미 봤어요 제외·토스트, 디즈니+/넷플릭스 못 봄 대안 추천·보기 전환, 검색 열기 정직 표기, 모바일 390 제목↔↗ 간격 ≥8px·2열 빠른 필터) · 1440/1280/390/360/320 넘침 0 · JS 오류 0.

## v7.2.1 — 모바일 필터 1줄 접힘 — 첫 화면 포스터 카드 6장 (2026-12-31)

> 모바일(≤767px)에서 5줄(~290px)을 차지하던 OTT 3×3 · 빠른 필터 · 검색을 **48px 1줄 컴팩트 바**(「내 OTT · 전체 ▾」 + 🔍 44×44)로 접고, 탭하면 OTT 3×3 + 빠른 필터 + 초기화 · 링크 복사 · 완료 패널이 아래로 펼쳐진다(배경 스크림·재탭·Esc 로 접힘, `aria-expanded`/`aria-controls`, 선택 시 「넷플릭스 + 티빙」 1줄 요약). `390×844` 첫 화면 카드 4→**6장** · 필터 290→**48px(−83%)** · 데스크톱(≥768px) v7.2 기준선 동일 · 감사 **286/286** · `data/`·`.github/` 0줄 · `og/*.png` 무변경 · 라이브 캡처 `v721-live-mobile-collapsed.png` · `v721-live-mobile-open.png` · `v721-live-desktop.png`.

## v7.2 — 전수 검수 6건 수정 + 복수 OTT 선택·조합 URL/브라우저 기억·링크 복사 (2026-12-31)

> v7.1 전수 검수 6건(데이터·오탈자, 모바일 바텀시트 티빙 누락, 01→04 번호 결번, 질문 보드 고도화, 스크림·320px 정렬·가중치 위계, 전체 44편 실시간 카운트)을 전부 반영하고, **복수 OTT 선택 + `?ott=netflix,tving` URL 쿼리 · localStorage 기억 · `링크 복사`**를 더했다. 감사 **272항목 전부 통과** · `data/`·`.github/` 0줄 변경 · `og/*.png` 무변경 · 공유 카드(사진 저장) 부활 0 · `!important` 5 유지. 라이브 캡처: `v72-live-desktop.png` · `v72-live-questions.png` · `v72-live-all44-netflix.png` · `v72-live-taste.png` · `v72-live-data.png` · `v72-live-bottomsheet.png` · `v72-live-multi-ott.png`.
- **검수 6건**: ① Q4 예시에서 OTT 플랫폼명(`넷플릭스`) 제외 + 원본 데이터에 「넷플릭스」(다큐멘터리 시리즈 4위)가 엔티티로 잡힌 이유를 각주로 정직하게 표기 · Q6 앰버 콜아웃 `word-spacing .16em` 으로 `AI에 던진 / 많이 쌓인` 띄어쓰기 복원(렌더 공백 3→5.09px) ② 데스크톱 드로어·모바일 바텀시트 모두 `지금 볼 수 있어요 · 넷플릭스 · 티빙` 으로 통일 ③ 섹션 번호 `01 전체 목록 → 02 하나만 더 → 03 AI 6곳의 선택 → 04 데이터 출처` 연속 ④ 질문 보드에 질문 랭킹 점수·답변에 나온 작품 수 미니 바 + 1·2·3위 순위 칩·매칭 작품 포스터 썸네일·상대 막대·종합 점수(실제 dataset 값만)·행/배지/바 스태거 모션 ⑤ 포스터 스크림 하단 0.98 + 텍스트 섀도(픽셀 실측 최저 8.94:1), 가중치 3단 명암(t1 아이보리/앰버 · t2 앰버 · t3 muted), 320px 2줄 제목에서도 미터 바 하단 일직선 ⑥ 전체 44편 카운트가 선택 OTT·분야 필터와 실시간 연동(`44편 중 33편 볼 수 있음`).
- **복수 OTT 선택·조합 URL**: 개별 OTT 칩 켜고 끄기 토글(넷플릭스+티빙 → `넷플릭스 + 티빙으로 8편 · 무료 1 · 못 봄 0`, 넷플릭스+디즈니+ → `7편 · 무료 1 · 못 봄 1`), `전체`=전체 해제, `구독 없음`=`?ott=none`, 마지막 칩을 끄면 자동 `전체` 복귀. 게이지·3×3 카드·빠른 필터·전체 44편 카운트·`더하면 N편` 추천까지 합집합 기준. 선택 시 `history.replaceState` 로 `?ott=netflix,tving`·`localStorage` 동시 저장(쿼리 우선·재방문 복원), 상태 줄 끝 `링크 복사`(전체일 땐 숨김, 1.5초 `복사했어요`). **검증**: `scripts/screenshot_audit.py` **272/272** — v7.2 신규 34항목(Q4/Q6, 바텀시트 제공처, 섹션 번호, 질문 보드·모션·reduced-motion, 스크림 픽셀 대비, 가중치 위계·1440/360/320 미터 기준선, 복수 선택·URL·localStorage·쿼리 우선·링크 복사·44편 카운트, SSR).

## v7.1 — 공유 카드 삭제 · 모바일 칩/잘림 수리 · 하단 섹션 v7급 통일 + 심미성·인터랙션·UX 승격 (2026-12-31)

> 쓰지 않던 사진 저장(공유 카드) 섹션을 통째로 걷어내고, 모바일 `디즈니+` 칩 여백·2열 카드 잘림을 고친 뒤, `전체 44편` · `AI 비교` · `출처` 하단 3섹션을 상단과 같은 3단 표면(`#06070A` / `#101218` / `#181B24`)과 타이포 리듬으로 끌어올렸다. 감사 **238항목 전부 통과** · `data/`·`.github/` 0변경 · 공식 OTT SVG 8종 · Astryx 런타임 유지 · `!important` 5 유지.

- **공유 카드(사진 저장) 완전 삭제**: 홈에서 `#sharecard` 섹션·캔버스 미리보기·`결과 이미지 저장 · SNS 공유용 · PNG 1080×1350`·`결과 글 복사`·`공유하기` 버튼과 `ShareCard.js`·전용 CSS·Toast 의존을 전부 제거 — 71쪽 전수 grep 0건(`sharecard`·`shareCanvas`·`결과 이미지 저장`·`결과 글 복사`·`#share`), 번들에도 `drawShareCard` 없음. `Toast` 를 쓰지 않게 되어 import 도 정리.
- **모바일 390 수리**: `디즈니+` 처럼 긴 워드마크 칩도 좌우 **9.8px** 여백(≥6px) — 칩 `padding-inline 6px` · 도트 5px · 마크 14px · 글자 12.5px(≤380px 12px/13px, ≤340px 11px/11.5px 로 자동 축소, 360 8.7px · 320 6.1px). 모바일 2열 카드는 16:10 → **3:2 포스터 창** + 정보 블록 압축(115px, 제목↔배지 간격 35px)·**04 언내추럴** 크롭을 `50% 44%` 로 옮겨 포스터에 인쇄된 제목이 `04` 배지와 겹치지 않는다. `320`·`360`·`390` 문서 가로 넘침 **0px**(≤340px 빠른 필터 2×2·≤380px 칩 자동 축소). 카드 상단 스크림 추가로 배지 가독성 ↑.
- **하단 v7급 통일**: **전체 44편** — `#101218` 보드(18px 라운드) 안에 `분야` 세그먼트 트레이(`#181B24`, 선택 아이보리)·`44편` 카운트 칩, `01..44` 번호 칩·장르 카테고리 칩·상태 점·고스트 알약 `[바로보기 ↗]`·44×64 썸네일 호버 리프트. **AI 비교** — AI 6곳 가중치를 `#181B24` 카드 6칸 + 앰버/아이보리 미터 바로, 히트맵 범례·정렬 트레이 `#181B24` · 표 `#101218` · 상세 피드백 `#181B24` · 앰버 점 리드 · 질문 보드는 `#101218` 보드 + `#181B24` 질문 패널, 1위 행 앰버 워시. **출처** — Q&A 6장을 `#181B24` 2열 카드 + `01..06` 앰버 번호 배지로, `고전 1위 이유` 는 팝오버와 같은 앰버 콜아웃, 기술 상세는 `#101218` 카드.
- **심미성·인터랙션·UX**: 카드 호버 리프트(−3px)+포스터 줌(1.03)·active 프레스, OTT 토글 시 9칸 게이지 배경·글로우 0.32s 전환·못 봄 카드 poster dim/color 0.36s 페이드·`무료/못 봄` 배지 등장, 질문 탭 패널 `panelIn` 0.28s, 드로어 콘텐츠 `dwIn` 0.26s, 전체 44편 보드 페이드. `prefers-reduced-motion` 에서 transform·transition 전부 정지(0.01ms). 키보드 `/` 검색 포커스·`Esc` 검색어 지우기·데스크톱 검색창 `/` 키캡, 앵커 이동 시 스티키 내비 스크롤 패딩 고정, 문장 다듬기(`유 퀴즈 온 더 블록` 표기 일치, 가이드 문장 자연화).
- **검증**: `scripts/screenshot_audit.py` **238항목 전부 통과** — v7.1 신규 21항목(공유 잔존 0건 · 390 디즈니+ 칩 9.8/9.8px · 360/320 넘침 0·칩 여백·카드 3:2 · `#all44`/`#taste`/`#data` 3단 표면 실측 · 앰버 미터·번호 배지·콜아웃 · WCAG AA 7.26–10.21:1 · 호버 리프트/줌 · 게이지·포스터 페이드 · 패널/드로어 모션 · reduced-motion) · 1440/1280/390 가로 넘침 0 · JS 오류 0 · `data/`·`.github/` 0줄 변경.

## v7 — 다크 시네마 유지 · 0.1초 인지 3×3 포스터 카드 & 컬러 위계 (2026-12-31)

> 다크 테마는 그대로 두고, 정보가 안 읽히던 진짜 원인(단색 검정 + 얇은 테두리 + 글자 리스트 + 같은 흑백 칩)을 없앴다. 감사 **230항목 전부 통과** · `data/`·`.github/` 0변경 · 공식 OTT SVG 8종·Astryx 19종·`!important` 5 유지.

- **3단 표면 대비**: 캔버스 `#06070A` < 섹션/컨트롤 `#101218` < 카드/버튼 면 `#181B24`(상단 하이라이트 보더 `rgba(255,255,255,.09)` · 호버 `#212531`) — 밝기 차이만으로 히어로·필터·카드 그리드가 0.1초에 분리된다. 빠른 필터와 검색창은 `#181B24` 바 안에 수납해 OTT 칩과 역할을 갈랐다.
- **홈 1위 9편 → 3×3 포스터 카드 그리드**(데스크톱 3열 · 모바일 2열): 16:10 크롭 포스터 + 좌상단 `01`–`09` 순위 배지 + 하단 제목·장르·연도·OTT 한 줄 + 1탭 `[바로보기 ↗]`(모바일 44px 원형). 상태가 그림으로 먼저 말한다 — 볼 수 있음은 풀컬러+초록 점 · 유튜브 무료는 풀컬러+빨간 `무료` 배지 · 못 봄은 흑백 `opacity .28`로 꺼진 포스터+흰 `못 봄` 배지(디즈니+를 고르면 9장 중 8장이 즉시 꺼진다). 전체 44편·검색 결과는 01..44/01..15 컴팩트 리스트 유지. 첫 화면 1440×900에 카드 6장·모바일 390에 4장.
- **OTT 칩 브랜드 컬러 도트 6px**(넷플릭스 `#E50914` · 티빙 `#FF153C` · 쿠팡플레이 `#00A7F6` · 웨이브 `#1351F9` · 디즈니+ `#2A6BFF` · 왓챠 `#FF0558` · 라프텔 `#816BFF`) + 선택 시 아이보리 알약. **고전 1위 이유**를 실측 한 줄로: K-드라마 질문 8개 중 7개가 역대·일반 추천 질문(`?` 팝오버 + `#data`). **히트맵**은 5단 시네마 앰버/아이보리 램프(1–2 `#252832` · 3–5 `#4A3F33` · 6–8 `#B98A4E` · 9–11 `#F0DCB4`) — 네 단계 모두 WCAG AA(5.93–13.48:1), 홈·`/c/` 동일.
- **검증**: `scripts/screenshot_audit.py` **230항목 전부 통과** — v7 신규 항목(3단 표면 실측 · 3×3 그리드 16:10 382×239 · 호버 `#212531` · 디즈니+ 못 봄 카드 8장 opacity .28 · 브랜드 도트 7색 · 고전 이유 팝오버/`#data` · 첫 화면 카드 6장 · 모바일 2열 카드·44px `[↗]` · 히트 램프 AA · SSR 카드 9장) · 1440·1280·390 가로 넘침 0 · JS 오류 0 · `data/`·`.github/` 0줄 변경.

## v6.4 — 직관 UX 라이팅 · 시각 완성도 (2026-12-31)

> 줄어든 뼈대 위에서 말은 사람 말로, 숫자는 한눈에. 감사 **216항목 전부 통과** · `data/`·`.github/` 0변경 · 공식 OTT SVG 8종·Astryx 19종·`!important` 5 유지.

- **UX 라이팅**: 내비 `1위 9편 · 전체 44편 · AI 비교 · 출처` · 히어로 `볼 수 있음 8 · 무료 1 · 못 봄 0` / `구독 하나면 빈칸이 생겨요 (디즈니+ 0/9)` / 선택 시 `디즈니+로 0편 · 무료 1 · 못 봄 8` · `넷플릭스를 더하면 7편을 더 볼 수 있어요` · 히트맵 결론 `Gemini가 가장 많이 꼽고(65회), 네이버 AI탭은 3편을 빼놓았어요` · 범례 `답변 32개 중 언급 횟수 · 칸을 누르면 자세히` · 드로어 `AI 6곳 중 5곳 추천 · 네이버 AI탭만 0회` + 플랫폼명 버튼 `넷플릭스 ↗`·`티빙 ↗`. 평균 연식은 문장에서 빼 보조 배지(`평균 12.4년 된 작품`)로 분리.
- **디자인**: `8/9` 아래 9칸 세그먼트 게이지(볼 수 있음 초록 · 유튜브 무료 빨강 · 못 봄 어두운 칸 — 디즈니+를 고르면 8칸이 즉시 꺼짐), 행 `바로보기`는 소프트 고스트(호버 시 화이트, 대비 15:1), 히트맵은 NYT식 데이터 매트릭스(3px 격자 · 5px 라운드 · 0회는 옅은 `—` + 접근성 `0회`), 드로어 판정·막대·버튼 여백 리듬 정돈(0회 줄 muted · 플랫폼 마크).
- **검증**: `scripts/screenshot_audit.py` **216항목 전부 통과**(v6.4 신규 21항목: 게이지 9칸·상태색·디즈니+ 0/9 전환, 히어로 문구·연식 배지 분리, 행 버튼 대비·호버, 히트맵 `=` 없음·3px 간격·라운드·0회 대시, 드로어 플랫폼명 버튼, SSR 게이지·내비) · 1440/1280/390 가로 넘침 0 · JS 오류 0.

## v6.3 — 핵심 3곳 정보 다이어트: 홈 · 히트맵 · 드로어 (2026-12-31)

> 같은 설명을 좌·우·하단에 2~3번 반복하던 홈·히트맵·드로어 세 곳만 **한 화면 = 결론 1줄 + 숫자 1개 + 행동 1개**로 덜어냈다. 감사 **195항목 전부 통과** · `data/`·`.github/` 0변경 · 공식 OTT SVG 8종·Astryx 19종·`!important` 5 유지.

- **홈**: 히어로를 `2026 53주차 · 12.27` + `AI 6곳이 꼽은 1위` + 한 줄 설명(20자)으로, 우측은 큰 KPI `8/9` + `유료 8 · 무료 1 · 못 봄 0` + 훅 `디즈니+는 0/9 · 평균 12.4년 된 작품` 한 줄로 압축(244→134자, −45%). 필터 안내는 `내 OTT 선택`/`디즈니+ 선택 중`, 행 우측은 상태 점 + 텍스트 한 가지만(마크 이중 나열 제거).
- **히트맵**: 표 위 데이터 결론 1줄(`최다 Gemini 65회 · 최저 네이버 AI탭 3편 0회`), 컬럼 헤더는 한글 간결명 6개(풀네임·모델명은 title/aria), 우측은 `5/6` 하나만, 하단은 `숫자=언급 답변 수(32개 중) · 칸 클릭 시 자세히` 1줄 범례. 캡션+범례 157→76자(−52%), 헤더 174→63자.
- **드로어**: ① 포스터+제목+연도+`[바로보기 ↗]` ② `5/6곳 추천 · 네이버 AI탭 0회` ③ 언급 막대 6줄 + 하단 `출처: GenRank · TMDB`, 배경 히어로·긴 출처/방법론/버튼 제거(877→170자, −81%).

## v6.2 — 공식 OTT 마크 교체 · 전 사이트 전수 감사·디벨롭 (2026-12-31)

> 지적된 4종(왓챠·웨이브·디즈니+·라프텔)의 비공식/왜곡 마크를 공개 공식 배포 벡터로 바꾸고, 홈·검색·필터·전체 44편·드로어·공유 카드·`/w/`·`/c/`·`/ott/`·`/q/`·404 71쪽을 전수 감사해 실제 결함을 고쳤다. 감사 **187항목 전부 통과**. `data/`·`.github/workflows/weekly_refresh.yml` 0변경.

- **OTT 마크 4종을 공식 배포 벡터로 교체** (`web/src/logos.json` · `assets/logos/*.svg`, 원본 URL은 `logos.json`의 `_sources`):
  - **왓챠** — Wikimedia Commons `Watcha_logo.svg` 공식 WATCHA 워드마크에서 **W 글리프를 그대로** 발췌. 임의의 `skewX(-14°)`·`stroke-width="17"` 보정 제거.
  - **웨이브** — wavve.com 공식 CI `ci-wavve.svg`의 'wavve' 워드마크에서 **w 글리프를 그대로** 발췌. 사인 곡선(`~`) 폐기.
  - **디즈니+** — Wikimedia Commons `Disney+_logo.svg`의 공식 **Disney+ 워드마크**(Disney 스크립트 + `+`)를 그대로 사용. 색·그라데이션 아크 장식만 단색 마크 규칙에 맞춰 제외.
  - **라프텔** — 라프텔 공식 블로그(`blog.laftel.net`) 헤더의 **LAFTEL 워드마크 SVG(72×24)**에서 L 글리프를 그대로 발췌. 직각 L 블록 폐기.
  - **쿠팡플레이** — 공식 플레이 윙 path에서 임의의 `stroke-width="0.9"`를 빼고 채움 그대로 24높이 박스에 정규화. 넷플릭스 N · 유튜브 재생 · 티빙 T는 공식 path 유지.
  - 8종 모두 잉크 높이 **12.8px@14px (편차 0.0px)** 유지 — 14/15px 필터 칩 · 13px 행 마크 · 공유 카드 26px 마크에서 그대로 읽힌다.
- **공유 카드의 의미를 화면에서 바로 말한다**: 제목 `지금 고른 OTT 결과를 이미지 카드로 저장해요`, 버튼 `결과 이미지 저장 · SNS 공유용 · PNG 1080×1350` + `결과 글 복사`, 1줄 도움말 `SNS에 올리는 인증 카드예요…`. OTT를 고른 상태에서는 `— 필터를 바꾸면 카드도 바로 바뀌어요.`로 바뀐다. 단일 OTT(디즈니+)·구독 없음 상태의 캔버스 레이아웃(9행 · 최소 간격 194/205px)도 감사에서 실측.
- **외부 링크 강화**: 71쪽의 모든 외부 링크 1,048개(GenRank.com·OTT 검색·YouTube·GitHub 등)에 `target="_blank" rel="noopener noreferrer"` 일괄 적용(기존 `noopener`만 있던 것에 `noreferrer` 추가). OTT 링크는 전부 `title`/aria로 “검색 결과 페이지로 이동”을 정직하게 밝히고(검색 URL 69건 전수 확인), 드로어에서 GenRank 작품 링크를 가리키던 “포스터·배경 이미지: TMDB” 링크는 링크가 아닌 출처 문구로 바꿨다.
- **AI 6곳 이름 통일**: 무게 범례는 `네이버 AI 브리핑 / Naver AI Briefing`·`구글 AI 개요 / Google AI Overviews`인데 히트맵 열 헤더는 `네이버 브리핑 / Briefing`·`구글 개요 / Overviews`, 드로어 막대는 `네이버 브리핑`, 데이터 답변은 `네이버 AI 탭`으로 갈리던 표기를 데이터(`meta.panel`) 기준 한 이름으로 통일. “언급한 답변 32개 중 언급한 답변 수” 겹문장은 “칸의 숫자는 그 작품을 언급한 답변 수예요 — 32개 답변 가운데 …”로 정리.
- **작품 페이지 히어로 정리**: 킥커(`K-드라마 1위 · GenRank.com 2026년 53주차`)와 메타 줄에 두 번 나오던 `K-드라마 1위` 제거, 모바일 390에서 줄 끝에 홀로 남던 구분점 `·` 숨김.
- **토스트가 숫자를 가리지 않게**: 감사 스크린샷 흐름에서 저장·복사 토스트가 AI 6곳 히트맵/데이터 위에 남던 문제를 토스트 닫기로 정리(화면 아래 토스트 자체는 유지).
- **/c/ 서브페이지 히트맵 표 복구**: `/c/content-tv-kdramas/`의 “6곳은 각각 몇 번 언급했을까요” 표가 홈(`#tasteApp`) 전용 CSS 스코프 밖이라 네이티브 버튼·3중 라벨(`ChatGPTChatGPT챗GPT`)·맨 표로 깨져 있던 것을 SSR 표 스타일(`table.matrix--heat`)로 홈 히트맵과 같은 모습으로 복구 — 행 44px · 5단 램프 · 열/행 하이라이트 · 정렬 · 서브페이지 히트맵 감사 추가.
- **모바일 390 터치 타깃 44px 통일**: 빠른 필터 · 검색창 · `[바로보기]` · 서브페이지 버튼 · 질문 탭 · 히트맵 행 · 공유 버튼을 44px 이상으로(행 패딩 8→6px로 행 높이 77px 유지). 행 제목·썸네일(40×58)은 같은 동작(드로어 열기)의 인접 타깃이라 유지.
- **전수 감사**: 71쪽 로컬 링크 0건 깨짐 · 페이지마다 title/description/canonical/og:title·image·url/favicon/apple-touch-icon 완비 · 중복 id 0 · `<h1>` 페이지당 정확히 1개 · `<img>` alt 누락 0 · 외부 링크 rel 누락 0 · 헤더/푸터/건너뛰기 링크 71쪽 동일 · WCAG AA(본문 최저 5.37:1) · 1440/1280/390 가로 넘침 0 · JS 오류 0 · 깨진 이미지 0.
- **검증**: `scripts/screenshot_audit.py` **187항목 전부 통과** — v6.1 174항목 + v6.2 13항목(디즈니+/구독 없음 공유 카드 · 토스트 정리 · 서브페이지 히트맵 표(1280·390) · 71쪽 링크/외부 rel/메타/구조 · 공식 마크 `_sources` 8/8 · 공유 카피 · AI 이름 통일).
- **다시 빌드**: `python3 scripts/gen_logo_svgs.py` → `cd web && astryx theme build … && node node_modules/vite/bin/vite.js build` → `python3 scripts/build_site.py` → `python3 scripts/screenshot_audit.py`.

## v6 — 사용성·레이아웃 전면 개편 · 답 먼저 보여 주는 컴팩트 대시보드 (2026-12-30)

> 사용자가 직접 지적한 다섯 불편(모바일 OTT 필터 가로 스크롤 · 히어로/챕터 넘기기 · 보고 싶은 작품·시청 링크를 바로 찾기 · 정보량·화면 구성 복잡 · **포스터가 화면을 너무 차지**)을 모두 해결한 전면 개편. 데이터(`api-snapshot` · 2026-53주)와 Astryx 네이티브 구조는 그대로 두고, 홈·행 목록·서브페이지·감사를 Utility-first editorial calm 한 화면 철학으로 다시 썼다. 감사 **147항목 전부 통과**.

- **포스터 다이어트**: 풀블리드 시네마 히어로(540–720px)와 5열 포스터 월을 폐기하고 **컴팩트 대시보드(데스크톱 178px · 1280 174px · 모바일 220px)** 로 교체. 화면의 색은 은은한 그라데이션 틴트만 남기고, 포스터는 **44×64(모바일 40×58) 썸네일**로 줄였다 — 9편 썸네일 전체가 1440×900 뷰포트의 **1.96%**(v5 포스터 월 ≈ 50%)만 차지한다. 히어로 백드롭 0장.
- **첫 화면에 답부터**: `1440×900`·`1280×800`·`390×844` 모두에서 제목 + 1줄 부제 → **9개 OTT 필터 전부** → **큰 점수 `8 / 9 편 볼 수 있어요` + `볼 수 있어요 8 · 유튜브 무료 1 · 못 봄 0`** → 빠른 필터 4개 + 검색 → **9편 목록 첫 줄과 `[바로보기 ↗]`** 까지 한 화면에 들어온다(1440 6행 · 1280 4행 · 390 3행, 폴드 안).
- **OTT 필터 — 가로 스크롤 0**: 모바일 390의 `overflow-x: auto` + 페이드 마스크를 없애고 **3×3 그리드(114×44px, 44px 터치 타깃)** 로 9개를 전부 펼쳤다. `scrollWidth = clientWidth = 354px`, 라벨 잘림 0(`쿠팡플레이` 온전히 표시) · 마스크 없음 · 9개 모두 390px 뷰포트 안. 데스크톱 1440·1280은 한 줄 40px.
- **필름 챕터 스위처 폐기 → 목록이 곧 내비게이션**: 작은 9칸 챕터 바 · 히어로 스틸 크로스페이드 · Ken Burns · 좌우 스와이프/←→ 키를 제거. 9편 목록의 각 행에서 **분야(장르) 라벨이 카테고리 페이지 링크**, 행 제목·썸네일이 상세 드로어를 연다. 행마다 상태 점(초록 볼 수 있음 · 빨강 유튜브 무료 · 회색 못 봄) + OTT 벡터 마크 + 어디서 보는지.
- **1탭 시청 링크**: 9편 각 행과 44편 전체 목록 모든 행에 **`[바로보기 ↗]`**(선택 OTT 우선, 없으면 첫 제공처 URL) · 무료 **`[유튜브 ↗]`** · 불가 **`[못 봄]`** 액션을 바로 붙였다. 시청까지 클릭 `드로어 열기 → OTT에서 보기` 2–3번 → **1번**.
- **빠른 필터 + 인라인 검색**: `전체 (9) · 볼 수 있음 (8) · 무료 (1) · 못 봄 (0)` Astryx SegmentedControl 이 OTT 선택에 따라 즉시 갱신(넷플릭스 → 7·1·1, 구독 없음 → 0·1·8). Astryx TextInput 검색은 **44편 전체**에서 제목·장르를 찾는다(`드라마` → 15편, `핑계고` → 1편, `검색 지우기 ×` → 9편).
- **정보 다이어트 3층**: ① 답·9편 목록 → ② `전체 44편 보기`(Astryx Button, 접힘 기본 · 분야 SegmentedControl) · `하나 더 고르면?`(컴팩트 계산기) · `결과 저장` → ③ `AI 6곳의 선택` · `데이터 출처`. 섹션 여백 `clamp(72→120px)` → `clamp(40→64px)`, 섹션 제목 축소.
- **서브페이지 파리티**: `/c/ · /w/ · /ott/ · 404` 의 5열 포스터 그리드를 같은 컴팩트 행(`[바로보기 ↗]` 포함)으로 교체, `bhero` 배경 흐림 0.46→0.30 · 패딩 76→30px · 작품 포스터 204→112px(모바일 72px) → 작품 페이지 `bhero` 266px.
- **유지**: 투명 벡터 OTT 마크 8종(14px 광학 높이 편차 0.0px) · 공유 카드 04 「언내추럴」 4마크(다운로드 PNG 픽셀 프로브로 검증) · `!important` 5개 · Astryx 컴포넌트 19종(Theme · ToggleButtonGroup/ToggleButton ×9 · SegmentedControl · TextInput · Button · Badge · Drawer · BottomSheet · Toast · StatusDot · ProgressBar · Tooltip · HoverCard · Popover · Table · TabList/Tab · Collapsible) · `data/` 0변경 · `.github/workflows/weekly_refresh.yml` 0변경.
- **검증**: `scripts/screenshot_audit.py` **147항목 전부 통과** — 대시보드 높이 · 44×64 썸네일 · 폴드 안 9/9 OTT·점수·빠른 필터·검색·행 · 390 3×3 그리드(`scrollWidth ≤ clientWidth` · 라벨 잘림 0 · 44px) · 빠른 필터/검색 동작 · 행별 1탭 시청 링크 9/9 · 44편 전체 44/44(링크 42 + 못 봄 2) · 공유 PNG 1080×1350 + 04 4마크 · WCAG AA 최저 5.37:1 · 히트맵 4단 램프 AA · 1440/1280/390 가로 넘침 0px · JS 오류 0 · 깨진 이미지 0.
- **다시 빌드**: `cd web && /workspace/tmp_astryx/cli/node_modules/.bin/astryx theme build src/cinema.theme.js --out src/cinema.built.css && node node_modules/vite/bin/vite.js build` → `python3 scripts/build_site.py` → `python3 scripts/screenshot_audit.py`.

## v5 — 전체 고도화 · 챕터 내비게이션·시네마 모션 · OTT 마크 재구별 · 서브페이지·공유 카드 파리티 (2026-12-30)

> v4.1의 시네마 매거진·Astryx 네이티브 구조·실측 데이터(`api-snapshot` · 2026-53주)는 그대로 두고, 홈·서브페이지·공유 카드·모바일·모션·성능을 사이트 전체에서 한 단계 끌어올렸다. 감사 **162항목 전부 통과**.

- **히어로 스토리텔링 & 내비게이션**: 데스크톱 `←`/`→` 키(입력창·버튼·드로어 안에서는 동작하지 않음)·모바일 히어로 좌우 스와이프(42px 임계 · 700ms)로 01–09 챕터 이동. 크로스페이드 950ms + Ken Burns drift 9s(scale 1.065 → 1.0), `prefers-reduced-motion: reduce`에서는 transform·animation·transition 완전 정지. 활성·인접 백드롭 `loading="eager"` + `fetchPriority` high(활성)/auto(인접)/low(나머지), 아래 전체 목록 42장은 전부 `loading="lazy" · decoding="async"`.
- **모바일 챕터 01–09**: 캡션의 `01 / 09`를 유리 알약(`chapter__pos`)으로 승격하고, 9칸 진행 바는 지나온 칸(0.72 · 24px) · 현재 칸(30×5px 백색 + 글로우) · 앞으로(0.26 · 20px) 3단으로 읽힌다. `#chapterStatus` aria-live가 현재 챕터를 읽어 준다.
- **OTT 마크 v5 — 13px에서도 구별되게**: **왓챠**는 공식 W 글리프에 브랜드 고유의 기울어진 각도(`skewX(-14°)`)와 각진 조인을 적용한 기울어진 W로, **웨이브**는 소문자 w 대신 한 획의 사인 곡선(물결)으로 다시 빚어 13px 캡션에서도 서로 겹치지 않는다. **쿠팡플레이** 윙은 공식 path에 0.9단위 라운드 스트로크를 더해 13px에서도 얇은 결이 살아 있다. 세 마크 모두 광학 높이 12.8px@14px 유지(감사 실측 · 400% 캡션 크롭 `40-caption-marks-400pct.png`).
- **촉감 있는 마이크로 인터랙션**: OTT 토글 시 `8 / 9` 큰 숫자·범례 카운트(`npop`)·판정 문장(`swap`)이 미세하게 팝/슬라이드. 포스터 프레임·「하나 더 고르면」 행·드로어 출처 행까지 `:focus-visible` 링(2px 아이보리)과 호버 리프트(썸네일 -2px · 마크 이름 +3px · 진행 바 글로우). 드로어가 열려 있으면 토스트 뷰포트가 544px 비켜 앉아 드로어 본문을 가리지 않는다.
- **서브페이지 파리티**: 작품 페이지에 편집 킥커(`K-드라마 1위 · GenRank.com 2026년 53주차`)·커진 포스터(204px)·그린 액센트 바 판정 박스, 모든 서브페이지 섹션 제목에 `01`–`0N` 번호, 404는 6.4vw 디스플레이 타이틀, 질문 페이지는 같은 여백 리듬. 서브페이지 히어로 백드롭·포스터 `fetchpriority="high"`.
- **공유 카드 (1080×1350)**: 7종 마크의 실제 가로세로 비율로 폭을 계산해 행·스코프 줄을 그린다. 「내 OTT」 7곳을 모두 골라도 폭을 넘지 않게 자동 축소(최소 0.55배), `구독 없음` 상태는 큰 숫자·단위가 `1 / 9 편 무료로 볼 수 있어요`로 바뀐다.
- **카피**: 히어로 부제를 “AI 6곳이 모두 고른 1위예요” → “AI 6곳에 같은 질문을 던져 모은 이번 주 1위예요”로 바로잡아 순위 산출 방식을 정확히 말한다.
- **검증**: `scripts/screenshot_audit.py` **162항목 전부 통과** — 기존 142항목 + v5 20항목(키보드 ←/→ · 입력창 가로채기 방지 · 모바일 스와이프 · Ken Burns/크로스페이드 실측 · 백드롭 priority/eager·lazy · 카운트 팝 · reduced-motion · 토스트·드로어 비겹침 · 400% 캡션 마크 크롭 · 서브페이지 질문 2종·모바일 카테고리 · 작업 페이지 킥커·섹션 번호). `!important` 5개 유지 · Astryx 19종 유지 · `data/` 0변경 · `.github/workflows/weekly_refresh.yml` 0변경.
- **다시 빌드**: `python3 scripts/gen_logo_svgs.py` → `cd web && /workspace/tmp_astryx/cli/node_modules/.bin/astryx theme build src/cinema.theme.js --out src/cinema.built.css && node node_modules/vite/bin/vite.js build` → `python3 scripts/build_site.py` → `python3 scripts/brand_sheet.py` → `python3 scripts/screenshot_audit.py`.

## v4.1 — 디자인 정밀 디벨롭 · OTT 마크 재건 · 모바일 히어로·챕터 · 하단 밀도 (2026-12-30)

> v4의 풀블리드 시네마 히어로 · `@astryxdesign/theme-gothic` 네이티브 구조 · 데이터는 그대로 두고, 라이브 화면에서 바로 거슬리던 다섯 곳만 손봤다. 감사 **142항목 전부 통과**.

- **OTT 마크 8종 재건 (`web/src/logos.json` · `assets/logos/*.svg` · `scripts/gen_logo_svgs.py`)**: v4에서 어설펐던 4개를 공개 공식 벡터로 교체했다 — **티빙**은 위키미디어 `TVING_logo.svg`(CJ ENM, 2022)의 T 글리프를 발췌한 기하학 T(기존 아웃라인 스크린+재생 폐기) · **쿠팡플레이**는 공개 공식 심볼(플레이 윙) path(열린 링+재생 폐기) · **왓챠**는 공개 WATCHA 워드마크의 W 글리프 · **웨이브**는 공식 w 글리프를 13px에서 'N'처럼 뭉개지지 않도록 소문자 w 스트로크(둥글 두 골, 획 3.4/24)로 다시 빚음 · **디즈니+**는 우산/십자처럼 보이던 아크를 버리고 기하학 **D+**(같은 획 굵기) · **라프텔**은 돔+눈 대신 직각 **L** 모노그램. 넷플릭스 N · 유튜브 재생은 공식 path 유지.
  - **광학 정규화**: 8종 모두 글리프 높이를 24단위 박스의 22로 맞춰(14px 레일에서 실제 잉크 높이 **전부 12.8px, 편차 0.0px** — 감사 실측) 13·14·16px에서 같은 무게로 읽힌다. 스트로크 마크는 획 두께까지 포함해 측정한다.
- **모바일 390×844 히어로**: 세로 스크림을 단일 그라데이션 → **3겹(상 0.86 · 중 0.74 · 하 0.97 ~ `#08090B`)** + 좌하단 라디얼로 다시 깔고 텍스트 섀도를 넣어, **9개 스틸 컷 전부**에서 텍스트 아래 배경의 95퍼센타일 밝기로 계산한 WCAG 대비 최저가 **4.7:1**(기준 4.5)이 되게 했다(스틸별 자동 실측을 감사에 추가). `8 / 9` · 부제가 갯마을 차차차의 밝은 등대·하늘 위에서도 칼같이 읽힌다.
- **모바일 챕터 01–09 = 9칸 진행 바**: 390px에서 08·09가 잘리던 가로 스크롤 + 페이드 마스크를 폐기하고, 390px에 꼭 맞는 **9분할 진행 바**(세그먼트 35px · 터치 높이 44px · 활성 24×5px 백색 바 + 글로우, 현재 번호는 위 캡션 `01 / 09` 로 이동)로 바꿨다. `scrollWidth ≤ clientWidth` · 우측 끝 363px ≤ 390px · 번호 라벨 0개 노출을 감사에서 실측.
- **데스크톱 챕터 Tooltip 겹침 해소**: `ToggleButton` 의 자동 `tooltip`(above)을 `Tooltip placement="below"` 로 교체 — 툴팁이 「포스터로 보기」 버튼을 더는 가리지 않는다(감사: 툴팁 639–678px vs 스위치 하단 641px · 버튼 543–571px · 겹침 false). 챕터 전환 때 캡션 페이드(`chapIn` 520ms) · `1 / 9` 숫자 주변 자간·행간·간격을 다시 잡았다.
- **하단 섹션 전수 점검**: 드로어·바텀시트의 **AI 6곳 언급 표를 520px에서 잘리던 표 → 압축 바 목록**(6행 · 최다 강조 · 0회 회색)으로 교체 · 포스터 월 캡션 마크 광학 정규화 · 「하나 더 고르면」 썸네일 30×45 · CTA 에 화살표 · AI 6곳 모델·비중 행을 6열 그리드(헤어라인 구분)로 · 데이터 출처 Q&A 에 `01–06` 번호 · 히트맵 4단 램프를 다시 깔고 흰 글자/잉크 글자를 단계별로 갈라 **네 단계 전부 WCAG AA**(4.89–14.78:1, 감사 실측) · 질문 트랙 앞에 헤어라인 구분 · letter-spacing 0.14→0.08em 정리.
- **검증**: `scripts/screenshot_audit.py` **142항목 전부 통과** — JS 오류 0 · 깨진 이미지 0 · 가로 넘침 0px · 본문 대비 최저 5.37:1 · 히트맵 4단 램프 AA · 마크 광학 높이 편차 0.0px · 모바일 챕터 9칸 잘림 0 · 모바일 9스틸 최저 4.7:1 · `!important` 5개 유지 · Astryx 19종 마운트.
- **다시 빌드**: `python3 scripts/gen_logo_svgs.py` → `cd web && /workspace/tmp_astryx/cli/node_modules/.bin/astryx theme build src/cinema.theme.js --out src/cinema.built.css && node node_modules/vite/bin/vite.js build` → `python3 scripts/build_site.py` → `python3 scripts/screenshot_audit.py`.

## v4 — 시네마 매거진 전면 재구축 · 풀블리드 스틸 히어로 · 투명 벡터 OTT 마크 (2026-12-30)

> v3의 9칸 흰 스트립 · 네모 박스 앱 아이콘 로고 · `#0D0E10` 단색 대시보드 히어로를 전부 폐기하고, Apple TV+ × MUBI × A24 에디토리얼로 첫 화면부터 다시 빚었다. 데이터(`api-snapshot` · TMDB · 2026-53주) · 브랜드 B2(열린 뷰파인더 + 한 점) · UX 라이팅은 그대로다.

- **풀블리드 시네마 히어로**: 1위 9편의 TMDB 와이드 백드롭(w1280)을 9겹으로 쌓고(`.hero__backs`), `min-height: clamp(540px, 72vh, 720px)` · 100vw 스테이지에 **4겹 스크림**(좌→우, 상→하 `#08090B` 페이드, 비네트, 우하단 챕터 로컬 비네트)으로 본문 `#08090B` 에 자연스럽게 녹인다. 비활성 스틸은 `scale(1.055)` 에서 활성 시 `1.0` 으로 천천히 settle, 전환은 900ms 크로스페이드. 첫 화면(1440×900)에서 첫 포스터 행이 102px 폴드 안에 살짝 비친다(1280×800은 74px).
- **필름 챕터 인디케이터 01–09**: 우측 하단 슬림 유리 레일 안 9개의 Astryx `ToggleButtonGroup`(single). 각 버튼은 작은 가로 씬 바 + 번호(`01`–`09`). **호버·클릭·포커스**하면 히어로 스틸이 크로스페이드되고 우측 캡션이 바뀐다 — `01 / 09 · K-드라마 1위` · 제목 · Astryx `Badge`(지금 볼 수 있어요 / 유튜브에서 무료 / 볼 수 없어요) + 어디서 볼지 · Astryx `Button` 「포스터로 보기 →」(해당 포스터로 스크롤 + 플래시). 호버 시 Astryx `Tooltip`(`Breaking Bad · 드라마 1위`).
- **매거진 마스트헤드**: 미세 캡션 `2026년 53주차 · AI 6곳의 1위 · 12월 27일 기준` / 시그니처 헤드라인 `AI 6곳이 1위로 꼽은 9편`(clamp 2.25→4.1rem, 800, -0.04em) / 라이브 판정 숫자 — 우아한 매거진 커버 숫자 `8 / 9` + `편 볼 수 있어요` + 한 줄 판정(`1편은 유튜브에서 무료로 볼 수 있어요`) + 다음 힌트(`티빙을 더하면 1편이 더 열려요`) + 범례(`Astryx Tooltip` 3종). 넷플릭스 `7 / 9` · 디즈니+ `0 / 9` · 구독 없음 `1 / 9` 모두 실시간.
- **투명 벡터 OTT 마크 8종**: 넷플릭스(N 리본 · 공식 path) · 유튜브(공식 재생 path evenodd) · 티빙(아웃라인 스크린 + 재생) · 쿠팡플레이(열린 링 + 재생) · 웨이브(w) · 디즈니+(아크 + 플러스) · 왓챠(기하 W) · 라프텔(돔 + 눈) — 전부 **배경 없는 단일 컬러 인라인 SVG**(`currentColor`), 단일 원본은 `web/src/logos.json`, 공유 카드 캔버스용 파일은 `assets/logos/{key}.svg`(`scripts/gen_logo_svgs.py`). 구 160px 네모 PNG 로고 7종은 삭제. 레일 안 높이 14px(광학 13–15), 캡션 13px, 행 16px, OTT 페이지 제목 30px.
- **초슬림 플로팅 글래스 필터 레일**: `rgba(15,17,21,.66)` + `blur(24px) saturate(160%)` + 1px 유리 테두리 + inset 하이라이트, 36px 칩 9개가 데스크톱 한 줄. 선택하면 **아이보리 알약 + 브랜드 악센트 마크**(넷플릭스 `#E50914` · 티빙 `#FF153C` · 왓챠 `#FF2F87` …), 비선택은 은은한 모노크롬. 모바일은 44px 터치 + 가로 스크롤 + 우측 페이드 마스크.
- **갤러리급 포스터 월 · 섹션 리듬**: 포스터 아트웍 위 0건 원칙 유지(불가 작품만 저조도 + 마이크로 필 1개). 캡션은 **2줄 위계** — 제목 먼저, 아래 보조 메타(`K-드라마 · 2021`)+투명 벡터 마크. 「핑계고」 `무료` 태그에는 Astryx `HoverCard` 미리보기. 섹션 여백 `clamp(72px, 8vw, 120px)` · 헤어라인 `rgba(255,255,255,0.08)` · eyebrow 번호 `01`–`05` · 큰 제목 clamp 1.7→2.65rem. 전체 목록·하나 더 고르면·AI 6곳 표심(Table)·질문 8개(TabList)·데이터 출처(Collapsible)도 같은 리듬으로 통일.
- **Astryx 네이티브 테마(v4)**: `web/src/cinema.theme.js` — `@astryxdesign/theme-gothic` 확장. 토큰: `--color-background-body #08090B` · surface `#0F1013` · popover `#13151A` · muted `#15171C` · accent `#F5F5F4`/on-accent `#0B0C0E` · border `#26292E` · text `#F5F5F4`/`#A3A9B1`/`#80858E` · success `#4ADE80` · Pretendard · `--text-hero-size/leading/tracking` · `--font-size-6xl/7xl`. **컴포넌트 override 63개**: `toggle-button`(36px·pill·Pretendard) · `toggle-button-group` · `segmented-control`/`-item`(pill 32px · selected = 아이보리) · `badge`(success/neutral/warning 다크 변형) · `button`(radius 8) · `progress-bar` · `text-input` · `popover` · `tooltip` · `hover-card` · `toast` · `drawer` · `collapsible-trigger`/`content` · `tab` · `table*`(투명 · 헤어라인). `astryx theme build` → `web/src/cinema.built.css` + `genrank-cinema.js`. **`assets/style.css` 의 `!important` 는 5개뿐**(`[hidden]` 1 + `prefers-reduced-motion` 4) — v3의 100여 개 `!important` 덮어쓰기를 제거하고 Astryx 컴포넌트가 본래의 레이어(`@layer astryx-theme`) 안에서 스킨된다.
- **Astryx 실제 마운트 19종 유지**: `Theme` · `ToggleButtonGroup`/`ToggleButton`(OTT 레일 **+ 히어로 필름 챕터 01–09**) · `SegmentedControl`/`SegmentedControlItem` · `TextInput` · `Button`(챕터 「포스터로 보기」·공유·빈 상태·mchip) · `Badge`(챕터 판정·드로어 판정) · `Drawer` · `BottomSheet`(모바일 <640) · `Toast` · `StatusDot`(판정 킥커) · `ProgressBar`(하나 더 고르면) · `Tooltip`(범례·챕터·OTT 칩) · `HoverCard`(무료 태그) · `Popover`(편수 세는 방법) · `Table`(표심 히트맵) · `TabList`/`Tab`(질문 8개) · `Collapsible`(데이터 출처). 모조 CSS 컴포넌트 0건.
- **검증**: `scripts/screenshot_audit.py` **137항목 전부 통과** (JS 오류 0 · 깨진 이미지 0 · 가로 넘침 0px · WCAG AA 대비 최저 5.37:1 · 포스터 위 마크 0건 · 9칸 스트립 0건 · 네모 로고 `<img>` 0건 · 200% 크롭 `35-ott-rail-200pct.png`).
- **다시 빌드**: `python3 scripts/gen_logo_svgs.py` → `cd web && /workspace/tmp_astryx/cli/node_modules/.bin/astryx theme build src/cinema.theme.js --out src/cinema.built.css && node node_modules/vite/bin/vite.js build` → `python3 scripts/build_site.py` → `python3 scripts/brand_sheet.py` → `python3 scripts/screenshot_audit.py`.

## v3 — Art Direction 전면 승격 · 브랜드 리브랜딩 · Astryx 최대 적용 (2026-12-30)

> 아래 v3 기록의 9칸 라이브 스트립 · 판정 스플릿 · 네모 박스 OTT 로고 · `#0D0E10` 배경은 v4에서 위 내용으로 대체됐다. 브랜드 B2(열린 뷰파인더 + 한 점) · UX 라이팅 · Astryx 19종 구성을 이어받았다.

- **브랜드 리브랜딩**: `1` + 사선 타일을 폐기하고 **열린 뷰파인더 + 한 점** 심볼로 교체했다 — 둥근 프레임의 오른쪽 위 모서리가 열려 있고(볼 수 없는 1위), 안에는 초점 한 점만 남는다. 16px 파비콘 · 26px 헤더 · 180/512px 앱 아이콘 · OG 70장 · 공유 카드 · 푸터가 같은 기하를 쓴다. 워드마크는 `1` 숫자를 1.045em로 광학 보정하고 쉼표를 `-0.04em` 광학 정렬, 굵기 700 / 450 두 단계로 미묘하게 조절했다. 후보 5안을 16px·28px·112px·락업으로 나란히 렌더해 비교하고 하나를 채택했다(검수 시트 `docs/brand/brand-audit-sheet.png`).
- **히어로 판정 스플릿**: 거대한 `tabular-nums` 숫자(`8 / 9` → 넷플릭스 `7 / 9` → 디즈니+ `0 / 9` → 구독 없음 `1 / 9`) + 한 줄 판정(`1편은 유튜브에서 무료, 1편은 볼 수 없어요`) + 다음 행동 힌트(`티빙을 더하면 1편이 더 열려요`), 오른쪽에 **9칸 라이브 인디케이터 스트립**(볼 수 있음 밝음 · 유튜브 무료 레드 포인트 · 볼 수 없음 어둠). 칸마다 HoverCard 미리보기, 누르면 해당 포스터로 스크롤 + 플래시.
- **포스터 아트웍 100% 보호**: 포스터 위 OTT 로고·배지·순위 뱃지를 전부 제거. 공식 로고(16px)와 카테고리·순위·연도는 **포스터 아래 캡션 메타 행**으로 분리했고, 「핑계고」의 무료 표시는 캡션의 YouTube 마크 + `무료`다. 볼 수 없을 때만 흑백·저조도 + 중앙 마이크로 필 1개(`내 OTT엔 없어요` / `구독이 필요해요` / `국내 OTT엔 없어요` / `어디서 볼지 확인 중`).
- **필터 독 분리**: 9개 칩을 히어로 스플릿과 다른 독립 행에 중앙 정렬(데스크톱 한 줄 · 36px 칩), 모바일은 가로 스크롤 + 우측 페이드 마스크 + 44px 터치 타깃.
- **UX 라이팅 전면 재작성**: 해요체 생활 언어로 통일하고 1차 화면에서 TMDB·JustWatch·방법론 등 내부 용어를 걷어냈다. 온보딩(`내 OTT를 눌러 보세요 — 여러 곳을 함께 골라도 돼요`), 포스터 hover 힌트(`어디서 볼까? →`), 빈 상태·토스트·공유·표심·질문·데이터 출처까지 전 화면 반영.
- **Astryx 최대 적용 (실제 마운트 19종)**: `Theme` · `ToggleButtonGroup`/`ToggleButton` · `SegmentedControl`/`SegmentedControlItem` · `TextInput` · `Button` · `Badge` · `Drawer` · `BottomSheet`(모바일 <640px 작품 상세) · `Toast` · `StatusDot` · `ProgressBar` · `Tooltip`(스트립 범례) · `HoverCard`(스트립 칸 미리보기) · `Popover`(편수 세는 방법) · `Table`(AI 6곳 표심 히트맵) · `TabList`/`Tab`(질문 8개) · `Collapsible`(데이터 출처·기술 상세). 가짜 CSS 모조 컴포넌트 0건. 미사용: `Banner`·`Carousel`·`CommandPalette` 등 이 화면에 자연스러운 자리가 없는 것들.
- **검증**: `scripts/screenshot_audit.py` **113항목 전부 통과** (JS 오류 0 · 깨진 이미지 0 · 가로 넘침 0px · WCAG AA 대비 최저 5.21:1 · 포스터 위 로고 0건 · 히어로 숫자·스트립 상태 실시간 검증).
- **다시 빌드**: `cd web && /workspace/tmp_astryx/cli/node_modules/.bin/astryx theme build src/cinema.theme.js --out src/cinema.built.css && npx vite build` → `python3 scripts/build_site.py` → `python3 scripts/brand_sheet.py` → `python3 scripts/screenshot_audit.py`.

## v2 — 브랜드 · 실제 OTT 로고 · Astryx 런타임 (2026-12-30)

> 아래 v2 기록의 브랜드(1+슬래시 타일) · 포스터 위 로고 배치 · 한 줄 카운트 · `볼 수 없음` 표기는 v3에서 위 내용으로 대체됐다. 데이터·로고 번들·테마 구조는 그대로다.

- **브랜드 아이덴티티**: 기존 4칸 창문 아이콘을 폐기하고, 아이보리 라운드 타일에 **"1"을 가로지르는 클린 슬래시 컷** 심볼(`assets/favicon.svg` · `assets/brand/mark.png` · `assets/apple-touch-icon.png` · `assets/icon-512.png`)을 새로 만들었다. 워드마크는 `1위인데,`(굵게 아이보리) + `못 봅니다`(보통 회색) 두 무게로 문장의 호흡을 살렸고, 상단 내비·푸터·OG 70장 헤더·공유 카드 헤더까지 같은 시스템을 쓴다. 200% 확대 크롭은 `docs/screenshots/27-brand-200pct.png`.
- **실제 OTT 공식 로고**: TMDB/JustWatch 제공처 로고(넷플릭스 `gkBLKY6…` · 티빙 `eN8tQq…` · 쿠팡플레이 `uAoAk8…` · 웨이브 `cNHgGE…` · 디즈니+ `iLCmLL…` · 와챠 `amqBNt…`)와 라프텔 공식 아이콘(`static.laftel.net/favicon-152.png`), YouTube 공식 레드 재생 마크(Wikimedia 공식 SVG path)를 `assets/logos/`에 로컬 번들(160px PNG + `youtube.svg`). 필터 독 · 포스터 카드 · 44편 목록 · 하나 더 고르면 · 드로어 · 작품 상세 · OTT 페이지 · 공유 카드 PNG에 전부 배치했다.
- **용어·마이크로 카피**: `다 없다` → **`구독 없음`**, 포스터 가운데 배지 `내 OTT에 없음` → **`볼 수 없음`**, 「핑계고」류 무료 작품은 **YouTube 로고 + `무료`** 배지. 포스터 캡션에서 OTT 이름 중복 나열 삭제(연도만). 전역 `word-break: keep-all; overflow-wrap: break-word`.
- **Astryx 실제 사용 (런타임)**: 홈 상호작용을 **React 19 + Vite**(`web/`)로 옮기고 `@astryxdesign/core@0.7.36` · `@astryxdesign/theme-gothic@0.7.36`을 extends 한 자체 테마 `genrank-cinema`(`astryx theme build` 로 정적 CSS 빌드)를 쓴다. 실제 마운트되는 컴포넌트: `Theme`, `ToggleButtonGroup`/`ToggleButton`, `SegmentedControl`/`SegmentedControlItem`, `TextInput`, `Button`, `Drawer`, `Toast`(`useToast`), `StatusDot`, `ProgressBar`, `Tooltip`(칩 hover). 스타일은 `@layer reset, astryx-base, astryx-theme, genrank-overrides` 순서를 `assets/style.css` 첫 줄에 명시한다. 나머지 70개 정적 라우트·OG·SEO는 Python SSR 그대로이며, 홈도 SSR 마크업을 유지한 뒤 React 아일랜드가 컨트롤·목록·계산기·공유 카드를 다시 그린다(`assets/bundle/genrank.js` 919KB·`genrank.css` 360KB, 전부 자체 호스팅).
- **다시 빌드**: `cd web && npx astryx theme build src/cinema.theme.js --out src/cinema.built.css && npx vite build` → `assets/bundle/genrank.{js,css}` 갱신 후 `python3 scripts/build_site.py`.

## 누가, 언제, 왜 여는가

- **금요일 밤 10시, 소파.** "뭐 보지" 하며 AI에게 물어본 1위 작품이 내 OTT에 없는 경우가 있다.
- **OTT 앱을 켜기 직전.** 첫 화면에서 내 OTT를 한 번 누르면 바로 답이 나온다.
- **다시 오는 이유.** GenRank 한국어 지수는 매주 새 측정이 나온다. 이 서비스는 매주 월요일 06:00 KST에 다시 배포된다.

## 지금 되는 것

| 기능 | 화면·동작 |
|---|---|
| 내 OTT 선택 | **Astryx `ToggleButtonGroup`**(`@astryxdesign/core@0.7.36`) — `전체` + OTT 7곳(투명 벡터 마크 + 넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·와챠·라프텔) + `구독 없음` 칩, 여러 개 선택 가능, `localStorage`(`gr-ott:otts`)에 저장. 비선택 마크는 은은한 모노크롬, 선택 시 아이보리 알약 + 브랜드 악센트 마크. 데스크톱에서 글래스 레일은 한 줄 |
| **풀블리드 시네마 히어로 (v4)** | 1위 9편의 TMDB 와우드 백드롭을 9겹으로 쌓은 72vh 스테이지 + 4겹 스크림. 우측 하단 **필름 챕터 인디케이터 01–09**(Astryx `ToggleButtonGroup`)를 호버·클릭·포커스하면 스틸이 크로스페이드되고 캡션(`01 / 09 · K-드라마 1위` · 제목 · Astryx `Badge` 판정 · Astryx `Button` 포스터로 보기)이 바뀐다. 왼쪽에는 매거진 마스트헤드·라이브 판정 숫자 `8 / 9 편 볼 수 있어요`(넷플릭스 `7 / 9` → 디즈니+ `0 / 9` → 구독 없음 `1 / 9`)·한 줄 판정·다음 힌트·범례(`Tooltip`)·편수 설명(`Popover`) |
| **투명 벡터 OTT 마크 + 글래스 레일** | 넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔을 **배경 없는 단일 컬러 인라인 SVG**(`web/src/logos.json` → `assets/logos/{key}.svg`)로. 레일 안 14px 광학 통일, 선택 시 아이보리 알약 + 브랜드 악센트 마크 · 비선택 모노크롬. `rgba(15,17,21,.66)` + `blur(24px)` 초슬림 플로팅 글래스 레일, 데스크톱 한 줄 · 모바일 44px + 가로 스크롤 + 페이드 |
| **2:3 실제 포스터 그리드** | AI 6곳이 꼽은 1위 9편이 5열×2행 실제 TMDB 포스터(w500)로 들어온다. **포스터 아트웍 위에는 아무 것도 얹지 않는다** — 캡션은 2줄 위계: 제목 먼저, 아래 `분야 · 연도` + 투명 벡터 OTT 마크(13px). 「핑계고」는 캡션의 **YouTube 마크 + `무료`**. 볼 수 없는 작품만 흑백·저조도(`grayscale(1) brightness(0.28)`) + 중앙 마이크로 필 1개(`내 OTT엔 없어요`). 포스터 hover 시 `어디서 볼까? →` 힌트 |
| 포스터 상세 드로어 | 데스크톱은 **Astryx `Drawer`**(모달 `<dialog>` · 오른쪽), 모바일 640px 미만은 **Astryx `BottomSheet`**(높이 `tall` · 드래그 핸들 · 스크림) — 배경 이미지 · 포스터 · `Badge` 판정 · 어디서 보기(**OTT 공식 로고** + `에서 보기`) · AI 6곳의 선택 표 · GenRank.com 출처. Esc·바깥 클릭·닫기, 포커스 가둠, 배경 `inert` |
| 전체 목록 (44편) | 9개 분야 1~5위 44편 포스터 그리드(데스크톱 6열) — 순위는 포스터가 아니라 캡션 메타 행(`1위 · K-드라마 · 2021`)에. **Astryx `SegmentedControl`** 상태(전체·볼 수 있어요·유튜브 무료·볼 수 없어요) · 분야(한국드라마·해외시리즈·애니·예능·다큐) · 범위(44편 전체 ↔ 1위 9편만) + **Astryx `TextInput` 제목 검색** |
| **하나만 더 고른다면?** | 지금 고른 OTT를 기준으로 **안 고른 OTT마다 "+N편 열려요"(1위 9편 기준 · 1~5위는 +M편)**를 계산해 순위로 늘어놓는다. 줄마다 **OTT 로고 + 새로 열리는 작품의 미니 포스터 썸네일 + Astryx `ProgressBar`**, `추가하고 비교`를 누르면 그 자리에서 추가되고 Astryx `Button` 칩의 `×`로 뺀다. 아무것도 안 고른 기본 후보: 넷플릭스 +7 · 와챠 +4 · 티빙 +3 · 웨이브 +2 · 쿠팡플레이 +1 · 디즈니+ 0 · 라프텔 0. 맨 아래 "전부 보려면 최소 2곳 — OTT에 있는 1위 8편을 모두 보려면 넷플릭스 · 티빙. 나머지 1편(「핑계고」)은 유튜브에서 무료로 볼 수 있어요." |
| **결과 저장 (공유 이미지)** | 선택에 따라 실시간으로 다시 그려지는 **1080×1350 PNG** — 새 브랜드 심볼+두 무게 워드마크 헤더 · `내 OTT: [로고] 넷플릭스` · `7 / 9 볼 수 있어요` · 9편 목록(행 오른쪽에 **실제 OTT 로고 아이콘** 캔버스 드로잉) · 출처 · 사이트 주소. Astryx `Button` `결과 이미지 저장 (SNS 공유용)`/`결과 글 복사`/`공유하기`, 결과는 **Astryx `Toast`** 로 알린다 |
| **같은 질문을 물었는데, AI마다 1위가 달라요** | K-드라마 상위 10편 × AI 6곳 언급 횟수를 무채색 5단계 히트맵(0회는 빈칸)으로 — **Astryx `Table`**. **열 머리를 누르면** 그 AI가 고른 작품, **작품 이름을 누르면** 그 작품의 6곳 선택이 한 줄로 열린다. `순위대로` / `의견이 갈린 순` 정렬(Astryx `SegmentedControl`) |
| **질문 8개, 1위는 8번 바뀌었어요** | **Astryx `TabList`/`Tab`** — 탭 하나에 질문 하나(`Q1 · 기프트` … `Q8 · 오징어 게임`), 가로 스크롤 + 화살표 키, 패널에 상위 3편과 "종합 1위 「갯마을 차차차」는 이 질문에서 3위". 8개 패널 전부 첫 HTML에 들어 있다 |
| **데이터 출처 (#data)** | 차가운 스펙 표 대신 Q&A 6개("이 1위, 어디서 온 걸까요?" · "어디서 볼 수 있는지, 어떻게 알았나요?" · "언제 다시 바뀌나요?" …). 방법론·API·이미지 해상도·HTTP 200 확인 같은 기술·출처 상세는 **Astryx `Collapsible`** `데이터 출처·기술 상세 보기`에 그대로 남겨 두었다 |
| 빈 결과 처리 | 예: 디즈니+에는 1위·2~5위 모두 0편 → 안내와 "2~5위 보기" 버튼 |
| 작품 페이지 | 풀블리드 backdrop 이미지 히어로 + 포스터 + 판정 상자(지금 볼 수 있어요 / 유튜브에서 무료로 볼 수 있어요 / 볼 수 없어요 / 어디서 볼지 아직 확인 중이에요) + OTT별 바로 보기 + 「어떻게 1위가 됐나요?」 시트 + 6곳 선택 표 + 출처 |
| 페이지별 SEO | 70개 주소: 홈 1, 카테고리 9, 작품 44, OTT 7, 질문 9 (+ `404.html`) · 페이지마다 title·description·og:image(1200×630 PNG)·canonical·JSON-LD |
| 출처 표기 | 푸터·드로어·작품 페이지·공유 PNG·OG 70장에 `출처: GenRank.com` + `This product uses the TMDB API but is not endorsed or certified by TMDB.` (71개 HTML 전부 자동 검증) |

### 데이터 상태 (정직하게)

| 데이터 | 지금 상태 | 출처 |
|---|---|---|
| 순위·점수·질문·6곳 언급 수 | **실측 — GenRank API v2 스냅샷** (2026-53주, 에디션 2026-12-27, 방법론 v7.3, 수집 2026-12-30, 호출 29회·엔드포인트 27개) | `data/snapshots/2026-12-27.json` · `meta.genrank_source = "api-snapshot"` |
| OTT 제공 정보 | **실측 — TMDB API(JustWatch) 국내(KR)** (확인일 2026-12-30) | `data/availability.json` · `meta.availability_source = "tmdb"` |
| 포스터·배경 이미지 | **실측 — TMDB API v3** `poster_path` w500 · `backdrop_path` w1280 · 44편 중 **42편** 확보(42편 백드롭) · 이미지 URL HTTP 200 확인 · 수집 2026-12-30 | `data/availability.json` 의 `posters` 블록 |
| YouTube 무료 공개 | 「핑계고」·「살롱드립」·「짠한형 신동엽」 — 공식 YouTube 채널 무료 공개 예능이라 TMDB 제공처 대신 `yt_free` 로 따로 표시 | `build_dataset.py` `YOUTUBE_FREE` |

- **한계 셋**: ① TMDB/JustWatch 국내 제공처 목록에 **라프텔·유튜브**가 없어 라프텔은 0편으로 표시되고 유튜브 무료 공개는 잡히지 않는다(YouTube 무료 3편은 따로 표시). ② TMDB에서 작품을 찾지 못한 **2편** — 「유 퀴즈 온 더 블록」·「넷플릭스」 — 은 깨진 이미지나 오류 대신 다크 타이포그래피 포스터 프레임(`시청 정보 없음`)과 "시청 정보를 아직 못 찾았어요"로 처리하고, 볼 수 없다고 세지 않는다. 1위 9편은 9편 모두 포스터가 있다. ③ 제공 정보는 확인일 기준이며 바뀔 수 있다.
- AI 6곳 표심(모델별 언급 수)과 질문별 상위 3편은 지금 **K-드라마만** 받는다(다른 8개 카테고리는 질문 결과가 없고, 없는 데이터는 지어내지 않는다).
- "1위"는 품질·판매 순위가 아니라 "AI 6곳이 그 카테고리 질문들에서 가장 자주·앞서 언급한 작품"이다. 점수는 상한이 없어 같은 카테고리·같은 주 안에서만 비교한다.

### 이번 주(2026-53) 찾은 사실 — 화면에 박은 수치

- AI 6곳이 1위로 뽑은 **9편 중 8편은 국내 OTT에서 볼 수 있고, 1편(「핑계고」, 토크쇼 1위)은 국내 OTT에는 없고 YouTube에서 무료 공개**된다. 「갯마을 차차차」 넷플릭스·티빙, 「언내추럴」 넷플릭스·티빙·웨이브·와챠, 「강철의 연금술사: BROTHERHOOD」 티빙·쿠팡플레이·와챠, 「런닝맨」 넷플릭스·와챠.
- **넷플릭스 하나로 9편 중 7편**(+YouTube 무료 1편, 못 봄 1편 — 「강철의 연금술사: BROTHERHOOD」). 한 곳에서만 볼 수 있는 1위 3편(Breaking Bad·프렌즈·Our Planet, 모두 넷플릭스).
- **이번 주 1위가 바뀐 카테고리**: K-드라마 — 오징어 게임(지난주 1위) → 갯마을 차차차.
- **K-드라마 질문 8개에서 1위는 8번 모두 달랐다.** 1위: 기프트(요즘 방영), 사내맞선(로코), 철인왕후(사극), 모래시계(역대), 더 글로리(정주행), 괴물(스릴러), 갯마을 차차차(힐링), 오징어 게임(글로벌).
- K-드라마 상위 10편 표심: 「갯마을 차차차」는 6곳 중 5곳이 언급(네이버 AI탭 0회), 「시그널」은 Gemini 11회, 「비밀의 숲」은 Gemini 10회·네이버 AI탭 0회. Gemini는 이 10편에서 합쳐 65회 · 10편 모두에서 언급.
- 44편 전체 중 국내 OTT·YouTube 어디에도 없는 작품 5편(The Wire·유 퀴즈 온 더 블록·플래닛 어스 2·넷플릭스·차마고도).

## 실행해 보기

정적 사이트라 빌드 도구가 없어도 된다. Node.js 없이 Python 3.12만 쓴다.

```bash
cd contests/genrank-ott
python3 -m http.server 8000      # http://localhost:8000
```

다시 빌드:

```bash
python3 scripts/build_dataset.py   # 스냅샷·TMDB → data/dataset.json
python3 scripts/build_site.py      # dataset.json → HTML 70쪽 + og/*.png + sitemap.xml + robots.txt + favicon + 404
python3 scripts/screenshot_audit.py   # Playwright: 1440 / 1280 / 390 검수 + 스크린샷 + audit-report.json
python3 scripts/test_fetch.py      # 실측 수집 스크립트 목 서버 테스트 (네트워크·키 불요)
python3 scripts/fetch_genrank.py --selftest
python3 scripts/fetch_tmdb.py --selftest
```

의존성: `pillow`(OG 이미지), `playwright`(검수 선택). 사이트 자체는 의존성 0. 홈의 React/Astryx 번들은 `web/`에서 미리 빌드해 `assets/bundle/`에 커밋해 두므로 배포에는 Node가 필요 없다.

## 실측 수집 (이미 연결됨)

1. **GenRank API 키** — https://www.genrank.com/api-key. 한도 10회/분 · 100회/일 · 1,000회/월, **일요일 KST엔 10회/분 · 100회/일**.
2. **TMDB API 키** — https://www.themoviedb.org/settings/api (무료).
3. 키는 GitHub Actions Secrets(`GENRANK_API_KEY`, `TMDB_API_KEY`)에만 있고 저장소에 없다. 로컬 실행용 `.env.example` → `.env` 는 커밋하지 않는다.
4. 실행:

```bash
export GENRANK_API_KEY=grk_...
export TMDB_API_KEY=...
python3 scripts/fetch_genrank.py                      # data/snapshots/{week_start}.json + latest.json
python3 scripts/fetch_tmdb.py                         # data/availability.json (KR) + posters(poster w500 · backdrop w1280)
python3 scripts/build_dataset.py && python3 scripts/build_site.py
```

- `fetch_genrank.py` 는 **일요일 KST 에는 실행을 거부**한다(측정일·저한도). 필요하면 `--force`.
- `fetch_tmdb.py` 는 제공처와 함께 `/tv/{id}` 상세 응답에서 `poster_path`(w500)·`backdrop_path`(w1280)·`vote_average` 를 받아 이미지 URL HTTP 200 을 확인한 뒤 `availability.json` 의 `posters` 블록에 저장한다.
- `build_dataset.py` 는 `data/snapshots/latest.json`(API 스냅샷) → `data/availability.json`(TMDB) → 없으면 `data/source/*` 순으로 읽는다.
- rent/buy(대여·구매)는 이 서비스의 질문("내 구독 OTT에 있나")과 달라 offers 에 넣지 않는다.

## 배포

### GitHub Pages

1. 공개 저장소 `layr8x/genrank-ott`.
2. Settings → **Pages → Build and deployment → Source: GitHub Actions**.
3. Secrets 에 `GENRANK_API_KEY`, `TMDB_API_KEY` 가 들어 있다.
4. `scripts/build_site.py` 의 `PUBLIC_ORIGIN` = `https://layr8x.github.io/genrank-ott`. 내부 링크는 전부 상대 경로다.
5. main 에 푸시하면 `deploy.yml` 이 커밋된 사이트를 그대로 배포한다. `Weekly refresh · Monday 06:00 KST` → Run workflow 로 수동 실행도 된다.

### 주간 자동 갱신 — `.github/workflows/weekly_refresh.yml`

- `cron: "0 21 * * 0"` = **UTC 일요일 21:00 = KST 월요일 06:00**. 일요일 KST 수집을 피한다(한도 10/분·100/일).
- 흐름: `fetch_genrank.py` → `fetch_tmdb.py` → `build_dataset.py` → `build_site.py` → 데이터 커밋 → Pages 배포.
- 브라우저에서는 GenRank/TMDB 를 **호출하지 않는다**(키 노출 0). 수집은 빌드 시점에만.

## 쓴 GenRank.com API 경로 (v2, 전부 GET · `language=ko`)

| 경로 | 쓰임 | 결과를 어디에 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주가 `completed` 인지 확인 | `meta.week_start` |
| `GET /models?language=ko&scope=national` | 측정 패널 6곳 이름·가중치 | `meta.panel` |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 카테고리 순위(1~5위 저장, 지난주 순위 포함) | `categories[].top`, 카테고리·작품·OTT 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 질문 목록·질문 랭킹 점수 | `categories[].questions[]`, `/q/` 페이지 |
| `GET /questions/{slug}/results?language=ko` | 4주 `cells_4w` 가중 합산으로 질문별 상위 3개·브랜드 수 | `questions[].top3`, `questions[].brands` |
| `GET /categories/{key}/matrix?language=ko&limit=10` | 표면(모델)별 4주 언급 수 | `categories[].model_mentions` (6곳 선택 표) |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 카테고리 key 확인 | 터미널 출력 |

- 카테고리 key 9개: `content-tv-kdramas`, `content-tv-drama`, `content-tv-comedy`, `content-tv-jdramas`, `content-tv-anime`, `content-tv-reality`, `content-tv-talk`, `content-tv-docseries`, `content-tv-variety`.
- 원문 링크: 카테고리 `https://www.genrank.com/ko-kr/c/{key}`, 엔티티 `https://www.genrank.com/ko-kr/e/{slug}`.

## 페이지·주소

| 주소 | 수 | 내용 |
|---|---|---|
| `/` | 1 | 풀블리드 시네마 히어로(백드롭 스틸 9겹 · 필름 챕터 01–09 · 라이브 판정 8/9) · 글래스 OTT 레일 · 1위 9포스터 · 전체 목록 44편 · 하나만 더 고른다면? · 결과 저장(공유 PNG) · AI 6곳의 선택 · 질문 8개 · 데이터 출처 |
| `/c/{key}/` | 9 | 카테고리 1~5위 포스터, 풀블리드 배경, 질문 8개 보드(K-드라마), 6곳 선택, 같은 분야 |
| `/w/{slug}/` | 44 | 작품 상세: 풀블리드 배경 + 포스터 · 판정 · OTT별 바로 보기 · 어떻게 1위가 됐나요? · 6곳 선택 · 출처 |
| `/ott/{ott}/` | 7 | OTT별 "볼 수 있어요 / 볼 수 없어요 / YouTube 무료 공개 / 2~5위까지 넓히면 / 다른 OTT" |
| `/q/content-tv-kdramas/` · `/q/content-tv-kdramas-{1..8}/` | 9 | 질문 8개 목록과 질문별 상위 3편 |
| `sitemap.xml`, `robots.txt`(Allow + Sitemap), `404.html` | | |
| `og/*.png` | 70 | 1200×630 공유 그림 (페이지마다 문구 다름) |

- 첫 HTML 에 본문이 전부 들어 있다(SSG). JS 는 칩·필터·드로어·히트맵·공유 이미지만 한다.
- `robots.txt` 는 `Allow: /` 이고 `noindex` 없음.

## 디자인 — 시네마 매거진 (Art Direction v4 → v4.1)

- **컨셉: Apple TV+ × MUBI × A24 에디토리얼.** 화면의 색은 전부 포스터·백드롭이 담당하고 UI 는 무채색(아이보리/화이트)만 쓴다.
  - **팔레트**: 본문 `#08090B` · 서피스 `#0F1013` · 팝오버 `#13151A` · muted `#15171C` · 헤어라인 `rgba(255,255,255,0.08)` · 글자 `#F5F5F4` / `#A3A9B1` / `#80858E` · 볼 수 있음 초록 `#4ADE80` 한 점 · 유튜브 무료 빨간 도트 `#FF453A`. 브랜드 악센트는 선택된 OTT 마크에만(넷플릭스 `#E50914` · 티빙 `#FF153C` · 쿠팡플레이 `#0E9BD8` · 웨이브 `#3D5CFF` · 디즈니+ `#11294D` · 왓챠 `#FF2F87` · 라프텔 `#7B5CFA` · 유튜브 `#FF0000`).
  - **Astryx 네이티브 테마**: `web/src/cinema.theme.js` 가 `@astryxdesign/theme-gothic@0.7.36` 을 extends 해 `genrank-cinema` 테마를 정의하고, `astryx theme build src/cinema.theme.js --out src/cinema.built.css` 가 `@layer astryx-theme` CSS 와 `genrank-cinema.js` 를 만든다. 토큰(`--color-background-body #08090B` · surface/popover/muted · accent/on-accent · border · text · success · Pretendard · `--text-hero-size/leading/tracking` · `--font-size-6xl/7xl`)과 **컴포넌트 override 63개**(`toggle-button` · `toggle-button-group` · `segmented-control(-item)` · `badge` variants · `button` · `progress-bar*` · `text-input` · `popover` · `tooltip` · `hover-card` · `toast` · `drawer` · `collapsible-trigger/content` · `tab` · `table*`)를 테마 안에서 조율한다. `assets/style.css` 는 `@layer reset, astryx-base, astryx-theme, genrank-overrides` 순서를 명시하고 사이트 고유 레이아웃·시네마 미학만 정의 — **`!important` 5개**(=`[hidden]` 1 + `prefers-reduced-motion` 4). 런타임은 React 19 아일랜드가 `@astryxdesign/core@0.7.36` 의 실제 컴포넌트 19종을 마운트하고(가짜 CSS 컴포넌트 0건), 나머지 70개 정적 라우트·OG·SEO 는 Python SSR 이다.
  - **서체 단일 체계**: 전 페이지 · 공유 PNG · OG 70장 전부 **Pretendard 한 서체**(가변 woff2 1벌, 외부 CDN 없음). 숫자에만 `tabular-nums`.
  - **단일 컨테이너**: `--wrap: 1180px`, 모든 섹션 좌우 엣지 오차 0px (Playwright 실측).
  - **상단 내비 56px sticky**: frosted obsidian(`backdrop-filter: blur(16px)`), 왼쪽 B2 심볼(열린 뷰파인더 + 한 점) + 워드마크 `1위인데, 못 봅니다`, 가운데 `전체 목록 · 하나 더 고르면 · AI 6곳의 선택 · 데이터 출처`, 오른쪽 `GenRank.com ↗`.
  - **히어로 (v4)**: 풀블리드 72vh 스테이지에 9편 TMDB 백드롭 스틸(크로스페이드 900ms · settle 7.2s) + 4겹 스크림, 마스트헤드(`2026년 53주차 · AI 6곳의 1위 · 12월 27일 기준` → `AI 6곳이 1위로 꼽은 9편`) + 매거진 커버 숫자 `8 / 9` + 우측 하단 필름 챕터 01–09(v4.1: Tooltip below · 캡션 페이드 · 모바일은 390px 9칸 진행 바). 스테이지 아래로 글래스 OTT 레일이 -30px 겹쳐 떠 있고, 첫 포스터 행이 폴드 안에 살짝 비친다(1440×900: 102px · 1280×800: 74px).
  - **캡션 2줄 위계**: 제목 먼저, 아래 `분야 · 연도` + 투명 벡터 OTT 마크(13px). 「핑계고」 `무료` 태그에는 Astryx `HoverCard` 미리보기. 포스터 위 로고·배지 0건(불가 작품만 저조도 + 마이크로 필 1개).
  - **타이포 프레임 폴백**: 포스터가 없는 2편(「유 퀴즈 온 더 블록」·「넷플릭스」)은 `어디서 볼지 확인 중` 키커 + 제목 + 분야·순위의 미니멀 다크 프레임. `img` 로드 실패 시에도 같은 프레임으로 조용히 바뀐다(깨진 이미지 0건).
  - **하단 섹션 전부 같은 리듬**: `clamp(72px, 8vw, 120px)` 여백 · `rgba(255,255,255,0.08)` 헤어라인 · eyebrow 번호 `01`–`05` — 전체 목록(44편) · 하나만 더 고른다면?(Astryx `ProgressBar`) · 결과 저장(1080×1350 공유 PNG, 벡터 마크 캔버스 드로잉) · AI 6곳의 선택(Astryx `Table` 히트맵) · 질문 8개(Astryx `TabList`) · 데이터 출처(Q&A + Astryx `Collapsible`).
  - **OG 공유 그림(1200×630, Pillow·Pretendard TTF)**: `#08090B` 바탕 + 왼쪽 kicker/헤드라인/서브/`출처: GenRank.com`/주소/TMDB 고지, 오른쪽 실제 TMDB 포스터 스택(최대 3장, 뒤로 갈수록 어둡게).
- **UX 라이팅**: 1차 화면에는 개발·통계 용어를 두지 않는다(해요체). 방법론·API·해상도·HTTP 200 확인 같은 기술 상세는 `#data` 의 접이식 `데이터 출처·기술 상세 보기` 와 푸터에 그대로 보존한다.
- **접근성**: `:focus-visible` 2px 링 · offset 3px, 드로어 열림 중 배경 `inert` + 포커스 가둠 + Esc 닫기, `aria-pressed` · `role="dialog"` · `aria-live`, `prefers-reduced-motion` 정지, 390·1280·1440px 가로 넘침 0px, WCAG AA 대비 최저 5.37:1.

## 폴더 구조

```
genrank-ott/
  index.html · 404.html · robots.txt · sitemap.xml        (생성물)
  c/{key}/index.html · w/{slug}/index.html · ott/{key}/index.html · q/…   (생성물, 70쪽)
  og/*.png                                                  (생성물, 70장)
  assets/style.css · enhance.js · favicon.svg · fonts/   (Pretendard 가변 woff2 + OG용 TTF 5종)
  assets/bundle/genrank.{js,css}                        (React 19 + Astryx 아일랜드 빌드 · cinema.built.css 포함)
  assets/logos/{key}.svg                                (v4 투명 벡터 OTT 마크 8종 · 원본 web/src/logos.json · 공유 카드 캔버스용)
  assets/brand/                                         (브랜드 심볼 B2)
  web/                                                  (Vite + React 19 + @astryxdesign/core 0.7.36 소스 · cinema.theme.js)
  data/
    dataset.json            빌드된 데이터(사이트 SSR·React 아일랜드 공용)
    categories.config.json  수집 카테고리 설정
    match.json              slug ↔ TMDB id
    availability.json       TMDB/JustWatch 국내 실측 + posters(poster w500 · backdrop w1280)
    unmatched.json          TMDB 에서 못 찾은 2편
    snapshots/2026-12-27.json · latest.json   GenRank API v2 스냅샷 (2026-12-30)
    source/genrank_2026-53.json      공개 페이지에서 확인한 2026-53 (대조용 폴백)
  scripts/
    build_dataset.py · build_fonts.py · build_site.py · screenshot_audit.py · brand_sheet.py · gen_logo_svgs.py
    fetch_genrank.py · fetch_tmdb.py · test_fetch.py
    play.py · verify_play.py · verify_play_js.mjs · audit_v15.py · capture_v15.py   (v15 오늘의 놀이 — 계산·검산·감사·캡처)
  docs/screenshots/         38장(감사 캡처 · 공유 PNG · 200% 크롭) + audit-report.json
  .github/workflows/weekly_refresh.yml · deploy.yml
  .env.example · .gitignore · README.md · VIDEO_SCRIPT.md · DEMO_VIDEO_STORYBOARD.md · SUBMISSION_COPY.md
```

`data/dataset.json` 하나로 사이트를 다시 그린다.

## AI 도구와 쓴 범위 (대회 규정에 따른 공개)

| 도구 | 쓴 범위 |
|---|---|
| Claude Code (Anthropic) | 코드 작성·테스트·문구 초안 보조. 기획·기능 결정·디자인 방향·데이터 해석·최종 검수는 사람. |
| GenRank.com API v2 | 2026-53주 순위·질문·6곳 언급 수 — API v2 스냅샷(2026-12-30, 호출 29회·엔드포인트 27개). 질문별 상위 3개·브랜드 수는 공개 페이지와 대조 일치. |
| TMDB API (JustWatch) | 국내(KR) OTT 제공 정보 + 포스터(w500)·배경(w1280) 이미지 — 2026-12-30 실측. 44편 중 42편 포스터 확보, 2편은 TMDB 미등록. |
| 글꼴 | **Pretendard 한 서체**(© 2021 Kil Hyung-jin, OFL 1.1) — 제목·본문·숫자 전부. 가변 woff2 1벌 + OG용 정적 TTF 5종(400~800) |

## 데이터 출처·고지

- 순위·점수·질문·언급 수: **출처: GenRank.com** (한국어 지수 2026-53주, 에디션 2026-12-27, 방법론 v7.3, GenRank API v2 스냅샷 2026-12-30).
- OTT 제공 정보·포스터·배경 이미지: TMDB/JustWatch — *This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.*
- 이 서비스는 GenRank.com 과 제휴하지 않았다. 점수는 같은 카테고리·같은 주 안에서만 비교한다. "1위"는 품질·판매 순위가 아니다.
- OTT 링크는 각 OTT 의 **검색 주소**로 넘어가 해당 작품을 찾는 방식이며, 제휴·광고 링크가 아니다.

## 알려진 한계

- TMDB/JustWatch 국내 제공처 목록에 **라프텔·유튜브**가 없어 라프텔은 0편으로 표시된다(YouTube 무료 공개 3편은 `YouTube 무료 공개`로 따로 표시).
- TMDB에서 작품을 찾지 못한 2편(「유 퀴즈 온 더 블록」·「넷플릭스」)은 타이포그래피 포스터 프레임과 "시청 정보를 아직 못 찾았어요"로 표시하고 없음으로 세지 않는다.
- 모델별 표심·질문별 상위 3편은 **K-드라마만** 실측이다. 다른 8개 카테고리는 질문별 결과를 지어내지 않는다.
- 카테고리는 GenRank 의 `TV 및 스트리밍` 9개다. 영화는 아직 넣지 않았다.
- 주간 자동 갱신(`weekly_refresh.yml`)은 데이터 파일만 커밋한다(빌드된 HTML/OG는 커밋하지 않음 — repo의 HTML은 수동 커밋이 필요하다). Actions 토큰에 `workflows` 쓰기 권한이 없어 워크플로 파일 수정은 저장소 소유자가 해야 한다.
- GenRank API 일일 한도(100회/일)를 하루에 여러 번 재실행하면 소진된다 — 소진 시 00:00 KST까지 429.
- v15 배틀의 「AI 6곳 우위」는 분야가 다른 작품을 나란히 놓으므로 분야별 순위가 아니라 **GenRank 지수(6곳 종합 점수)** 가 높은 쪽으로 정했다 — 지수가 정확히 같은 판(현재 데이터 0쌍)은 분모에서 제외한다. 첫 배틀 짝은 주(week_start)×내 OTT 선택으로 정해지는 결정적 조합이라 모든 사용자가 같은 첫 짝을 보고, 「한 판 더」부터 시드가 1씩 올라간다.
- v15 퀴즈 연속 주차는 「부록 AI 반전 퀴즈 3문항을 모두 답 보기」를 그 주 완료로 센다(정답/오답 개념이 없는 반전 퀴즈라 공개 여부만 센다 · 같은 주 재공개는 중복 계산하지 않음). 「주간 내 기록 리포트」는 이 기기의 찜·시청 기록 기준이다.

## 검증 기록

- **v15.0 라이브**(https://layr8x.github.io/genrank-ott/, 커밋 `3023e7d`, Actions run `53138439918` success) — HTTP/2 200(`last-modified 2027-01-01 12:28:41 GMT`) · 라이브 `index.html` 에 `#playApp` SSR(탭 3 · 배틀 카드 2 = 지구마불 세계여행 vs 강철의 연금술사: BROTHERHOOD · `og:image ?v=14` 불변 · heroApp < playApp < appendix 순서) · 라이브 Playwright 실클릭 — 3탭 → `67%` · 오늘의 1편 `거침없이 하이킥` · `누적 3판 · 평균 AI 일치율 67%` · 디즈니+ 해지 → `₩84,000` · 콘솔 오류 0 · 실패 요청 0 · 1440·390 가로 넘침 0 · 390×844 영수증 bottom 788 ≤ 844 · 놀이 머리 top 869 > 844(폴드 주인공 영수증 그대로).
- **v15.0 검증** — `verify_play.py` **37,416 checks · 0** · `audit_v15.py` **233/233** · `audit_v13.py` **699/699** · `verify_receipt.py` 195,829/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · GenRank 링크 86/86 HTTP 200 · `build_site.py` 70쪽 · `posters 42/44` · `data/*.json`·`.github/workflows/weekly_refresh.yml` MD5 불변(`c8ae28da…` · `139ccf11…`).
- **v7 라이브**(https://layr8x.github.io/genrank-ott/, 커밋 `14e4f09`, Actions run `52837495226` success) — HTTP 200 · Playwright 재확인: 1440×900 카드 9장·브랜드 도트 7색·표면 `rgb(6,7,10)` / `rgb(16,18,24)` / `rgb(24,27,36)` · 디즈니+ 「못 봄」 카드 8장 opacity .28 grayscale · 고전 1위 이유 팝오버/`#data` · JS 오류 0 · 가로 넘침 0 · 1280 `/c/` 히트 램프 h4 `rgb(240,220,180)` · 390 2열 카드 4장·`[↗]` 44px.
- `scripts/test_fetch.py` — 목 GenRank/TMDB 서버로 수집→빌드 파이프라인 **전부 통과**.
- `scripts/screenshot_audit.py` — 1440×900(홈·넷플릭스·전체 목록·AI 6곳의 선택·출처와 안내·기술 상세·공유·드로어) · 1280×800(홈·하나 더 고르면·추가 후·AI 6곳의 선택·작품 상세·카테고리·OTT별·404) · 390×844(홈·넷플릭스·드로어·전체 목록·하나 더 고르면·AI 6곳의 선택·출처와 안내)에서 **JS 오류 0 · 가로 넘침 0px**, 자동 검증 **77건 전부 통과**: 컨테이너 정렬(좌우 오차 0px, 폭 1180px) · Pretendard 한 서체만 로드 · Astryx 토큰 값 · OTT 필터 한 줄(1440·1280) · 5열×2행 2:3 포스터 그리드(첫 줄 바닥 720px ≤ 900) · 기본 `9편 중 8편 볼 수 있어요 · 1편 YouTube 무료` · 넷플릭스 `9편 중 7편 볼 수 있어요 … 1편은 볼 수 없어요` · 흑백 필터 `grayscale(1) brightness(0.28)` + `볼 수 없음` · 핑계고 YouTube 로고 + `무료` 뱃지 · 브랜드 락업(1+슬래시 타일 · 두 무게 워드마크) · Apple touch icon · keep-all 실측 · 필터 독 공식 로고 7 · Astryx 런타임 마운트/레이어 순서 · Toast · 타이포 프레임 `시청 정보 없음` 2편 · 모든 `<img>` `complete && naturalWidth > 0`(51~53장, 깨진 이미지 0) · 히트맵 열/행/의견이 갈린 순 · 질문 보드 Q02 · `#data` Q&A 6개 + 접이식 기술 상세 · 공유 PNG 1080×1350 · 드로어(포커스·inert·Esc) · 하나 더 고르면 계산기 · 작품 상세 풀블리드 배경 1306px · 모바일 하단 시트 · 1차 화면 개발 용어 0 · TMDB 고지 71쪽 전부 · 로컬 링크 전부 해석 · OG 70장(홈 1200×630).
- `python3 scripts/build_site.py` — 70쪽 + og 70장 + sitemap 70 + robots + favicon + 404 exit 0 · `posters 42/44`.
- 라이브(https://layr8x.github.io/genrank-ott/, 커밋 `d88e451`) — HTTP 200 · Playwright로 재확인: 1440×900 / 390×844에서 JS 오류 0 · 이미지 51장 전부 로드 · 가로 넘침 0px · Pretendard 로드 · 기본 `9편 중 8편 볼 수 있어요 · 1편 YouTube 무료` → 넷플릭스 `9편 중 7편 볼 수 있어요 · 1편 YouTube 무료 · 1편은 볼 수 없어요` · 캡처 `25-live-desktop-1440.png` · `26-live-mobile-390.png`.
