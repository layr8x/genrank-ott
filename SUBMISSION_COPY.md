# 《AI 추천 청문회 — AI 추천 감사 · OTT 해지 청구서 · 내 OTT 7일 TV 편성표》 — GenRank.com 개발·영상 공모전 2027 제출 문안 (v18.0 · 2027-01-02)

> **v18.0 (2027-01-02 · 판결연동 · 3라운드 타임머신 · 뉴스급 발견 2장 · G1/G4)** — 커밋 `51223395cfc10f2f991243313531e9250592d012 (short `5122339`)` · Actions `Deploy GitHub Pages` run **53212787716** `success` · 라이브 https://layr8x.github.io/genrank-ott/ **HTTP/2 200** · `last-modified Fri, 01 Jan 2027 22:57:58 GMT`.
> ① **판결연동(장식 탈피)**: [유죄] → 「사건 선고 · 유죄 확정」 + **[해지 집행 모드]** 배너(빨간 인주 `#B42318` 테두리)·청구서 빨간 강조·**해지 실행 도구 자동 펼침**·CTA [청구서 · 해지 도구 열기] / [무죄] → 「사건 선고 · 무죄 확정」 + **[본전 회수 모드]** 배너·편성표 카피 전환·**정주행 체크리스트(이번 주 바로 볼 N편 1탭 체크 `gr-ott:binge_v1`)**·**본전 타이머 탭 자동 전환**·CTA [정주행 체크리스트 · 본전 타이머 열기] · `?v=guilty|innocent&ott=…` 새로고침 복원 유지. ② **타임머신 3라운드**: 시드(`?tmseed=N`·[3편 다시 뽑기]) 3편 연속 맞히기 → 성적표 `당신의 평균 연도 vs AI 6곳 1위 평균 2013.6년` · `AI는 당신보다 N년 과거에 삽니다` · 결과 1줄 복사 · 9편 둘러보기 유지. ③ **뉴스급 발견 2장**: 증거 6호 **합의 vs 외톨이** — K-드라마 9편(플랫폼명 오인 1건 제외) 중 AI 6곳 전원 언급 **6편(66.7%)** · 5곳만 3편(빠진 한 곳은 셋 다 네이버 AI탭 0회) · **외톨이 추천 0편** · 언급 최다 「오징어 게임」 34회 > 1위 「갯마을 차차차」 33회 / 증거 7호 **신작 단가** — 2020년 이후 1편당 월 요금 티빙 **₩688**(₩5,500÷8) · 넷플릭스 ₩700(₩7,000÷10) · 왓챠 ₩1,580(₩7,900÷5) · 웨이브 ₩1,833(₩5,500÷3) · 쿠팡플레이·디즈니+·라프텔 **0편 → ∞** · 분모 44편 중 연도 확인 42편·2020+ 16편(OTT 13 + 유튜브 3). ④ **G1** 채널 우선순위 1줄 안내(OTT 기본 순서 · 갯마을 차차차 티빙→넷플릭스 예시) · **G4** 390 파레토 이름 약칭(`넷플·티빙·웨이브·왓챠`) 1~2줄.
> 검증: `audit_v17.py` **328/328** · `audit_v16.py` **386/386** · `audit_v15.py` 233/233 · `audit_v13.py` 694/694 · `verify_court.py` **152/0** · `verify_findings.py` **204/0** · `verify_receipt.py` 195,829/0 · `verify_play.py` 37,416/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `data/*.json`·`.github/`·`og/*.png` **81개 MD5 불변** · 캡처 `docs/screenshots/v18-*.png` 6장.

> **v17.1 (2027-01-02 · v17.0 전수 감사 R1~R4·Y1~Y6 전수 수리)** — 커밋 `48f40b460163371c27cc38d30315f9de85bd544a` (short `48f40b4`) · https://github.com/layr8x/genrank-ott/commit/48f40b460163371c27cc38d30315f9de85bd544a · Actions `Deploy GitHub Pages` run **53206841437** `success` · 라이브 https://layr8x.github.io/genrank-ott/ **HTTP/2 200** · `last-modified Fri, 01 Jan 2027 22:07:15 GMT`. ① **R1** 2막 기본 순간 칩 `…몇 편 보는지 30초 만에` → `…30초 만에 확인하세요.` ② **R2** `제2~5호 증거` 배지 390·320 2줄(85×39px) → 전 해상도 1줄(92×22px) ③ **R3** 390 영수증 10px 미만 글자 **63개 → 0개**(최소 10.5px, 주요 11px) · 원문 링크 5종·순간 칩 **40px 이상 히트영역**(`.rcpt__deep`/`.rcpt__srclink`/`.acard__link` 42 · `.sprog__src`/`.bench__src` 41.7 · `.moment` 42) ④ **R4** 홈 출처 탭·영수증에 「다음 자동 갱신: 1월 4일(월) 06:00 KST · weekly_refresh.yml」 + GitHub 워크플로 링크 ⑤ **Y1** 부록 탭 번호 대비 4.42:1 → 5.97:1 · audit_v17 rgba 합성 대비로 부록 펼침 검사 + 데스크톱 「자동 갱신」 4.05:1 → 5.3:1 ⑥ **Y2** 320 3막 제목 TV 아이콘 인라인 ⑦ **Y3** 증거 카드 H3 어절 공백 2.64px → 4.30px(390)·4.39px(1440) ⑧ **Y4** `6곳 합산 …` → `6곳 중 Gemini 65회(최다) · ChatGPT 37회 · … · 네이버 AI탭 24회(최소) — 곳별 합산` ⑨ **Y5** 390 `.freshbar` 374×34px → 178×30px 축약 배지 + 3.5초 페이드 ⑩ **Y6** `자동 갱신· 점검` → `자동 갱신 · 점검` · `요금÷편수 너머` → `요금 계산 너머`.
>
> 검증: `audit_v17.py` **241/241**(188→241) · `audit_v16.py` 348/348 · `audit_v15.py` 233/233 · `audit_v13.py` 694/694 · `verify_findings.py` 154/0 · `verify_court.py` 95/0 · `verify_receipt.py` 195,829/0 · `verify_play.py` 37,416/0 · `data/*.json`·`.github/workflows/weekly_refresh.yml`·`og/*.png` 81개 MD5 불변 · 캡처 `docs/screenshots/v17-*.png` 6장 재촬영 + `v171-*.png` 11장. 영상 촬영·YouTube 업로드·contest 제출·`공모전_마스터_대장.md` 수정 없음(지시대로 보류).

> **v17.0 (2027-01-02 · 「AI 추천 청문회」 3막 완전체 — 독창성 정면돌파)** — 커밋 `636abb5bfb3488011c1c191458fab51e168efbc3` (short `636abb5`) · https://github.com/layr8x/genrank-ott/commit/636abb5bfb3488011c1c191458fab51e168efbc3 · Actions `Deploy GitHub Pages` run **53194293251** `success` · 라이브 https://layr8x.github.io/genrank-ott/ **HTTP/2 200** · `last-modified Fri, 01 Jan 2027 20:21:42 GMT` · 라이브 콘솔 오류 0 · 실패 요청 0 · Hahmlet 로드 확인 · 1440 가로 넘침 0. 첫 화면부터 "계산기·점검표" 인상을 벗고 **호외(號外) · 공판정 · 감열지 청구서 · TV 편성표** 한 세계관(오프화이트 종이 `#EDE6D6` · 먹색 잉크 `#16130E` · 붉은 인주 `#B42318` · 황동 `#9A7B2C` · 호외 제목 Hahmlet OFL 서체)으로 다시 짰다. **제1막** 「AI 추천 청문회」 호외 마스트헤드(h1 「AI 추천 청문회」 · 부제 「AI 6곳은 2013년에 멈춘 채 당신의 OTT 구독료를 낭비하게 했는가?」) · **피고석 AI 6곳**(Gemini · ChatGPT · 네이버 AI탭 · Claude · 구글 AI 개요 · 네이버 AI 브리핑 — 누르면 K-드라마 상위 10편 실측 언급 수) · **제1호 증거 타임머신**(「프렌즈」 포스터+제목만 보고 연도 슬라이더 1990~2026 → [연도 판정 확인] 1탭 → 「당신 예상: 2021년 → 실제: 1994년 (32년 전!)」 + 「AI 1위 9편 평균 2013.6년작 — AI 시계는 12.4년 전에 멈춰 있어요.」 + GenRank 원문 ↗ · [다른 증거 작품]으로 9편 순환) · **제2~5호 증거** = 기존 「AI 추천 감사」 4장(시간 왜곡 12.4년 · 표심 격차 0회 · 접근성 격차 0편 · 순위 고착 7/8). **제2막** [유죄 — 구독료 낭비 인정] · [무죄 — 그래도 볼 만함] 1탭 판결 → 붉은 인주 스탬프 + 사건번호 2026-W53 + 요약 1줄 + [판결문 공유 링크 복사](`?v=guilty&ott=tving,disneyplus` · localStorage `gr-ott:verdict_v1` · 프라이빗 모드 메모리 폴백) → **피해자 손해배상 청구서**(기존 감열지 영수증 100% 무회귀). **제3막** **내 OTT 7일 TV 편성표** — AI 1위 9편을 월~일 21:00 + 주말 2부 22:30으로 편성(내 OTT에 있으면 방송·채널·컬러 포스터, 없으면 빨간 「결방」 도장 + 「넷플릭스에 있음」) → 「현재 조합(티빙+디즈니+)으로 이번 주 9편 중 3편 방송 · 6편 결방!」 + [넷플릭스 추가해 결방 채우기] 1탭 → 결방 6편 → 1편 · 청구서 실시간 연동.
>
> 검증: `verify_court.py` **95 · 0**(129 상태×3 판결문 공유 · 9편×37연도 판정 · 129 상태 편성표 Python↔JS↔naive) · `audit_v17.py` **188/188** · `verify_findings.py` 154/0 · `verify_receipt.py` 195,829/0 · `verify_play.py` 37,416/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `verify_genrank_links.py` 86/86 200 · `audit_v13.py` 694/694 · `audit_v15.py` 233/233 · `audit_v16.py` 348/348 · `data/*.json`·`.github/workflows/weekly_refresh.yml`·`og/*.png` 81개 MD5 불변 · `og:image ?v=14` 불변 · 캡처 `docs/screenshots/v17-*.png` 6장. 영상 촬영·YouTube 업로드·contest 제출·`공모전_마스터_대장.md` 수정 없음(지시대로 보류).


> **v16.2 (2027-01-02 · v16.1 전수 감사 R1·R2 + Y1~Y10 전수 수리)** — 라이브 https://layr8x.github.io/genrank-ott/ HTTP/2 200. ① **R1** 파레토+교체 비교 동시 펼침 겹침(1440 35,209px² · 390 23,558px²) → **겹침 0px² 세로 스택**(닫힘 반반 한 줄 유지) ② **R2** 카드 03 **확인된 국내 OTT·유튜브 미제공 3편(6.8%) · 확인 중 1편(「유 퀴즈 온 더 블록」)** — 부록 02·04와 일치 ③ **Y1** 모바일 부록 탭 **2×2 그리드**(4탭 화면 안·높이 44) ④ **Y2** 터치 판정면 **40~44px**(투명 `::after` + 부록 탭·체크박스 24·공식 링크 24·도구 버튼 40·순간 칩 24 실크기, 폴드 회귀 0) ⑤ **Y3** 해요체 통일 · **Y4** h2 「몇 년 전」 NBSP · **Y5** 「8개 분야·한 개 분야」 · **Y6** 「연도 확인 42편 중 16편(38.1%)」 · **Y7** 320·390 말줄임 0 · **Y8** 「코미디 시리즈는 평균 27.6년 전 작품」 · **Y9** `<title>`·og·twitter·JSON-LD 「AI 추천 감사 · OTT 해지 영수증」(`og/*.png`·`?v=14` 불변) · **Y10** `_form_desc.txt`(1,996자)·`_form_tools.txt`(499자)·README·SUBMISSION_COPY 최신화(오프라인 문구 정정).
>
> 검증: `audit_v16.py` **348/348** · `verify_findings.py` **154/0** · `verify_receipt.py` 195,829/0 · `verify_play.py` 37,416/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` 699/699 · `audit_v15.py` 233/233 · `data/*.json`·`.github/workflows/weekly_refresh.yml`·`og/*.png` MD5 불변 · 캡처 `docs/screenshots/v162-*.png` 6장.

> **v16.1 (2027-01-02 · v16.0 캡처 전수 재검수 흠 6건 수리)** — 커밋 `ac684f9` · Actions `Deploy GitHub Pages` run `53166652514` `success` · 라이브 https://layr8x.github.io/genrank-ott/ HTTP/2 200 · `last-modified Fri, 01 Jan 2027 16:33:58 GMT`.
> ① 출처 딥링크 `K-드라마 분야 ↗` 하이픈 절단 0(nowrap·inline-block · 1440·390·320 1줄) ② `이 브라우저에 저장됨` 체크 인라인 SVG 1.5px(글리프 0) ③ 감사 카드 제목 balance·외톨이 0 · 본문 2~3줄 핵심 포인트+숫자 강조 · 부제 `·` 간격 · 카드 높이 358→334·410→404·434→426·337→331px ④ 검색 0건 중복 목록 숨김 · 검색창 우측 여백 40px ⑤ 편향 진단 보조문 12px·WCAG AA 10.8:1·2줄 ⑥ 320×720 영수증 여유 2→21.8px · 1024×768 알약 여유 2→15.1px.
> 검증: `audit_v16.py` **251/251**(6건 자동 assertion) · `verify_findings.py` **139/0** · `verify_receipt.py` 195,829/0 · `verify_play.py` 37,416/0 · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` 699/699 · `audit_v15.py` 233/233 · `data/*.json`·`.github/workflows/weekly_refresh.yml`·`og/*.png` MD5 불변 · 캡처 `docs/screenshots/v161-*.png` 10장.

> **붙여넣을 곳** https://www.genrank.com/ko-kr/contest → 개발 트랙 → 작품 제출
> **기준 데이터** GenRank.com 한국어 지수 **2026-53주** (에디션 2026-12-27, 방법론 v7.3) — GenRank API v2 스냅샷(2026-12-31 확인, `meta.confirmed_at 2026-12-31T00:19:06+09:00`) + TMDB/JustWatch 국내(KR) OTT 제공 정보(2026-12-31 확인) + OTT 공식 최저 유료 요금(2027-01-01 확인)
> **제출 마감** 2027-01-11(월) 23:59 · 결과 발표 2027-01-19(화) · 인기상 집계 2027-01-15(금) 18:00

## v16.0 현황 (2027-01-01 · v15 공식 감점 5축 돌파 · 커밋 `94c135e6a2b9e7867121b36021bbef0ef3dcdec8`)

- **커밋**: `94c135e6a2b9e7867121b36021bbef0ef3dcdec8` (short `94c135e`) — https://github.com/layr8x/genrank-ott/commit/94c135e6a2b9e7867121b36021bbef0ef3dcdec8 · 직전 제출 커밋 `a6600b7a5b50da701781458420882777d5c9f094`(v15 · 60.3/80)
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP/2 200** · `last-modified Fri, 01 Jan 2027 14:45:16 GMT` · GitHub Actions `Deploy GitHub Pages` run **53153741897** `success` · 라이브 콘솔 오류 0 · 1440·390·320 가로 넘침 0)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (`data/dataset.json` md5 `c8ae28da…` · `weekly_refresh.yml` md5 `139ccf11…`) · `og/*.png` MD5 불변 · `og:image`/`twitter:image` `?v=14` 그대로 · 영상 촬영·YouTube 업로드·contest 제출·`공모전_마스터_대장.md` 수정 없음(지시대로 보류).
- **검증**: `verify_findings.py` **139 · 0** (발견 4가지 — snapshot·availability 원문 독립 재계산 · Python↔Node↔SSR · 딥링크 HTTP 200 목록 대조) · `verify_receipt.py` **195,829 · 0** · `verify_play.py` **37,416 · 0** · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` **699/699** · `audit_v15.py` **233/233** · `audit_v16.py` **251/251** · GenRank 링크 86/86 HTTP 200.
- **캡처(라이브 빌드, 전수 육안 검수)**: `docs/screenshots/v16-first-1440.png` · `v16-first-390.png` · `v16-first-320.png` · `v16-receipt-src-2x.png` · `v16-audit-1440.png` · `v16-audit-390.png` · `v16-play-tabs-1440.png` · `v16-play-tabs-390.png` · `v16-battle-result-1440.png` · `v16-battle-result-390.png` · `v16-fresh-ok-1440.png` · `v16-fresh-loading-1440.png` · `v16-fresh-slow-1440.png` · `v16-fresh-error-1440.png` · `v16-fresh-offline-390.png` · `v16-empty-receipt-1440.png` · `v16-empty-search-1440.png` · `v16-empty-play-390.png` (18장).
- **제출 폼 문안**: `docs/demo/_form_desc.txt` 1,996/2,000자 · `docs/demo/_form_tools.txt` 496/500자 (v16 갱신 — 도구·데이터 사실 기재 원칙 유지).

### v16.0 핵심 변경 — v15 공식 심사 감점 5축(+15.9점) 정면 돌파

v15 실제 AI 심사 60.3/80 (v9 53.6 → +6.7). 감사평 5곳: 디자인과 만듦새(이모지 아이콘 0.5/3) · GenRank.com 연결(첫 화면 원문 딥링크 3.3/5 · 주간 자동 갱신 미확인 1.7/2) · 안정성(빈 자료·느린 응답·가져오기 실패 0.5/3) · 데이터의 새 쓰임(요금÷편수 이상 발견 없음 0/5) · 독창성(빨간펜과 겹침 0.3/2 · 발상 0.8/5).

1. **디자인과 만듦새 — 이모지 아이콘 전면 제거 → 1.5px 라인 SVG**: `web/src/icons.jsx`(IconBattle 카드 두 장 · IconTimer 스톱워치 · IconCoins 동전 더미 · IconFlame · IconCheck · IconRetry) ↔ `scripts/play.py ICONS`·`scripts/receipt.py SAVED_CHECK_ICO` 같은 path. 탭 라벨 `10초 배틀 · 본전 타이머 · 누적 절약`, 「봤어요」·「찜」·「이 브라우저에 저장됨」·「동일 예산 최강 조합」의 ✓·🔥·⚔️·⏱·💰 전부 제거. `audit_v16.py` 가 렌더 DOM 텍스트 노드·aria-label·title·placeholder 와 빌드 HTML 71쪽 전수에서 이모지 문자(`U+1F000~1FAFF` · `U+2600~27BF` · `U+FE0F` · `U+200D` · `U+2B00~2BFF` · `U+231A~23FF`) **0건** 검증. 모바일 `390×844`·`320×720` 핵심 화면 캡처 6장 추가 · README 상단 배치.
2. **GenRank.com 연결 — 첫 화면 영수증 출처 줄 안에 실제 원문 딥링크 3종**: `원문 「갯마을 차차차」 ↗ · K-드라마 분야 ↗ · 질문 «역대 최고의 한국 드라마는?» ↗` — 내 OTT가 커버하는 AI 1위 작품(첫 번째) → 그 분야 → K-드라마 실제 질문 페이지. `?ott=watcha` → 「언내추럴」·일본 드라마, `?ott=none` → 종합 1위로 실제로 바뀐다(`scripts/receipt.py deep_links` ↔ `web/src/receipt.js deepLinks`). 모든 URL 은 `docs/screenshots/genrank-link-audit.json` HTTP 200 목록 안. README 최상단에 `weekly_refresh.yml` 의 실제 cron(`0 21 * * 0` UTC = 매주 월요일 06:00 KST · 주석 인용)과 `assets/freshness.json` 새 주 확인 로직을 코드 인용 수준으로 기술.
3. **안정성 — 느린 응답 · 빈 자료 · 가져오기 실패 실동작 + Playwright 실측**: `web/src/FreshApp.jsx` 최신 주차 확인 칩(고정 · 레이아웃 높이 0) — 300ms 넘으면 스켈레톤 + 「최신 주차 확인 중…」 · 3.5초 타임아웃 「응답이 느려요 — 내장 데이터(2026-53주)로 계속 보여드려요」 + [다시 시도] · abort/HTTP 500/깨진 JSON → `role=alert` 「최신 주차를 불러오지 못했어요 …」 + [다시 시도] → 복구 · 오프라인 안내. 빈 자료: OTT 0곳 영수증 「아직 고른 OTT가 없어요」+[예시로 보기] · 검색 0건 「…에 맞는 작품이 없어요」+[필터 초기화] · 본전 0편 「아직 본 작품 없음」 · 누적 절약 0원. `audit_v16.py` 가 실제 route 지연·차단·500·깨진 JSON·오프라인을 주입해 전부 검증(어느 경우에도 영수증 ₩84,000 그대로 · JS 오류 0).
4. **데이터의 새 쓰임 — 「AI 추천 감사」 4장 (`#audit`, 영수증 바로 아래 · 놀이 위)**: ① **시간 왜곡** AI 1위 9편 평균 12.4년 전 작품(평균 제작연도 2013.6년 · 최신 「핑계고」 2022 · 최고령 「프렌즈」 1994) · 2023년 이후 0편 (같은 44편 중 2020년 이후 16편 38.1%인데도) ② **표심 격차** K-드라마 1위 「갯마을 차차차」를 네이버 AI탭은 답변 32개에서 0회 언급(네이버 AI 브리핑 9회 · ChatGPT 8회 · Gemini 5회 · Claude 4회 · 구글 AI 개요 7회) · 최대 격차 「비밀의 숲」 Gemini 10 vs 네이버 AI탭 0 · 합산 Gemini 65 · ChatGPT 37 · 네이버 AI탭 24 (60칸) ③ **접근성 격차** AI 1~5위 44편 중 디즈니+(월 ₩7,000) 0편 · 라프텔(월 ₩9,900) 0편 · 넷플릭스 25편(56.8%) · 1위 7/9 · 넷플릭스 없이 보는 1위 2편(강철의 연금술사 · 유튜브 무료 핑계고) · 국내 OTT·유튜브 어디에도 없는 4편(9.1%) ④ **순위 고착** 지난주에도 1위였던 8곳 중 7곳이 이번 주 그대로(바뀐 곳 K-드라마 한 곳 · 비교 가능 39편 중 22편 56.4% 순위 불변 · 바뀐 17편 중 12편 70.6% ±1칸). 모두 `scripts/findings.py` ↔ `web/src/findings.js` ↔ 원문 독립 재계산 삼중 검산 (`verify_findings.py` 127/0) · 카드마다 실제 GenRank 원문 링크 3개.
5. **독창성 — 「AI 추천 감사(Audit) 영수증」 정체성**: h2 「AI가 “1위”라고 추천한 9편 — 몇 년 전 작품이고, AI끼리 얼마나 갈리나」·eyebrow 「AI 추천 감사 · 데이터가 드러낸 4가지 · 요금÷편수 너머」·nav 「AI 감사」. 10초 배틀 결과에 **내 선택 vs AI 편향 진단** 추가 — 「내가 고른 3편 평균 2016.7년작(9.3년 전 · 2020년 이후 2/3편) — AI 1위 9편 평균 2013.6년작(12.4년 전 · 2020년 이후 3/9편)보다 3.1년 최신이에요.」(Python `battle_diagnosis` ↔ JS `battleDiagnosis`).
6. **회귀 0 · 이모지 제거로 갱신한 기존 감사 단언(텍스트만 — 기능 단언 불변)**: `audit_v15.py` 6건(탭 라벨·「찜」·「봤어요」·「N주 연속」 문구) · `audit_v13.py` 6건(「이 브라우저에 저장됨」·「동일 예산 최강 조합」 ✓ 제거) · `verify_receipt.py` 10건. 검사 수 그대로(v13 699 · v15 233 · receipt 195,829). v15·v14·v13 기능 전부 계승.

## v15.0 현황 (2027-01-01 · 커밋 `3023e7d`)

- **커밋**: `3023e7d37c45abf25d8b439435dac105a0ef76ad` (short `3023e7d`, 이전 `d47cc5d` = v14.1 OG 이미지·메타 교체) — https://github.com/layr8x/genrank-ott/commit/3023e7d37c45abf25d8b439435dac105a0ef76ad · 문서 커밋 `a6600b7a5b50da701781458420882777d5c9f094`(short `a6600b7` = 라이브 HEAD · **제출 커밋**) — https://github.com/layr8x/genrank-ott/commit/a6600b7a5b50da701781458420882777d5c9f094
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP/2 200** · `last-modified 2027-01-01 12:28:41 GMT` · GitHub Actions `Deploy GitHub Pages` run **53138439918** `success` · 라이브 콘솔 오류 0 · 실패 요청 0 · 1440·390 가로 넘침 0)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (`git status --porcelain data .github` 빈 출력 · `data/dataset.json` md5 `c8ae28da…` · `weekly_refresh.yml` md5 `139ccf11…`) · `og:image`/`twitter:image` **`?v=14` 그대로**(감열지 영수증 OG 불변) · 첫 화면 폴드 주인공 영수증 그대로(1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720 · 390×844 영수증 bottom 788 ≤ 844 · 놀이 머리 top 869 > 844). 영상 촬영·YouTube 업로드·contest 제출·`공모전_마스터_대장.md` 수정 없음(지시대로 보류).
- **검증**: `verify_play.py` **37,416 checks · discrepancies 0** (배틀 풀 129상태 · 3판 짝 129×6시드 · AI 우위 44편 946쌍 · 일치율 129×8조합 · 누적 8세트 · 본전 129상태×5변형 · 목록 정렬 · 달 경계 · 절약/취소 · 퀴즈 연속 6주 · 주간 WoW 변동 16편 · KST 경계 · 메모리 폴백 — naive·Node(`play.js`) 삼중 검산) · `verify_receipt.py` **195,829 · 0** · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` **699/699** (v14.1 회귀 0) · `audit_v15.py` **233/233** · GenRank 링크 86/86 HTTP 200.
- **캡처(라이브 빌드, 전수 육안 검수)**: `docs/screenshots/v15-first-1440.png` · `v15-first-390.png` · `v15-battle-round.png` · `v15-battle-result.png` · `v15-breakeven-1440.png` · `v15-breakeven-390.png` · `v15-savings-1440.png` (7장).
- **시연 영상**: **https://youtu.be/az6VfBy_OEw** (전체 공개 · 2027-01-01 22:21 KST 게시 · 제목 «OTT 해지 영수증 시뮬레이터 — GenRank 데이터로 10초 만에 구독 낭비 판정 · v15 시연» · 61.9초 · 1920×1080 30fps H.264 High/AAC · 라이브 사이트 실클릭 녹화 · oEmbed HTTP 200) · 로컬 `docs/demo/genrank_v15_demo_1080p.mp4` · 컷시트 `docs/demo/_demo_v15_contact.jpg` · 증빙 `docs/demo/_youtube_v15_published.png`·`_youtube_v15_public_list.png`
- **제출**: **2027-01-01 22:25 KST v15 재심사 제출 완료** — 커밋 `a6600b7a5b50da701781458420882777d5c9f094` · 배포 `https://layr8x.github.io/genrank-ott/` · 시연 영상 `https://www.youtube.com/watch?v=az6VfBy_OEw` · 설명 1,923/2,000자 · 도구 498/500자 · 동의 체크 → **AI 심사위원 1차 점수 60.3/80** (v9 53.6 → +6.7) · 오늘 추가 심사 사용(다음 재심사는 2027-01-02 00:00 KST부터) · 증빙 `docs/demo/_genrank_v15_score_top.png`·`_genrank_v15_score_detail.png`·`_genrank_v15_score_criteria_1.png`·`_genrank_v15_score_criteria_2.png`·`_genrank_v15_submitted_confirm.png`·`_genrank_v15_form.png`

### v15.0 핵심 변경 — 「오늘의 놀이 · 내 기록」 매일 다시 여는 3종 루프 (설명 0줄 · 1탭)

첫 화면 감열지 영수증은 그대로 주인공. 영수증·파레토/교체 비교 줄 **바로 아래**, 부록 **바로 위**에 슬림 섹션 `#play`(감열지 카드 1장 · 큰 알약 탭 3개 높이 48px · 감열지/다크 대비). 전부 `data/dataset.json` 실데이터 + `localStorage` 실기록 — 서버 0 · 가짜 데이터 0 · `localStorage` 차단 시 메모리 폴백 0오류.

1. **① ⚔️ 10초 배틀** — 내 OTT(선택 OTT 기준 · 없으면 전체 44편 · 2편 미만 OTT는 전체 44편 폴백) 작품 2편을 **AI 점수·순위 숨긴** 큰 포스터 카드 2장(제목 · 분야 · 연도 · 내 OTT 도트·이름)으로 나란히. `AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!` · 진행 점 `○ ○ ○ → ● ○ ○ → ● ● ○ → ● ● ●` · **3번 탭하면 결과 카드** — `AI 6곳과 취향 일치율 67%`(AI 우위 = GenRank 지수 높은 쪽 · 점수 동점 판은 분모 제외 · 3판 모두 동점이면 `—`) + `오늘의 1편`(가장 많이 이긴 작품, 동률이면 마지막 선택 · 분야 순위 · 지수 · 실제 `GenRank 원문 ↗` 링크 · `[이거 봤어요]` → ② 본전 타이머 실시간 반영 · `[찜]` · `[한 판 더]` → 시드+1 새 조합). 누적 전적 `gr-ott:battle_v1` `{sets, rounds, matched, comparable, avg, last, favorites}` · `data-play-*` 속성으로 감사.
2. **② ⏱ 본전 타이머** — 내 OTT 작품 17편(선택 없음·구독 없음이면 전체 44편 · 찜 우선 → 이달 봤어요 → 기본 순서) 목록, 각 줄에 큼직한 `[봤어요]`(높이 44px). 1탭이면 이달 편당 단가 **₩12,500 → ₩6,250 → ₩4,167**(월 구독료 합 ÷ 이번 달 봤어요 편수 · 반올림) · 본전 게이지 `이달 목표 3편 중 2편 · 1편만 더!`(목표 알약 3/5/10편 · 진행률 33/67/100%) · **OTT별 본전 현황** `티빙 ₩5,500/3편 = ₩1,833` · 0편이면 `아직 본 작품 없음 · 1편 보면 ₩12,500`. `gr-ott:watchlog_v1` `{month:'YYYY-MM', watched:{id:date}, goal, history}` — **KST 달이 바뀌면 자동으로 새 달 기록 시작**, 이전 달은 `{month, count, goal}` 요약 히스토리(최근 12개) 보관.
3. **③ 💰 누적 절약 · 주간 리포트** — 현재 선택(또는 영수증 시뮬 중이면 그 해지 대상) OTT마다 `[해지했어요]` 1개 → 실제 월 요금 × 12개월이 즉시 합산 `지금까지 연 ₩84,000 아꼈어요` · 같은 버튼이 `[취소]` 로 바뀌어 되돌리기 · 0원이면 `해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!`. `gr-ott:savings_v1` `{canceled:[{ott,monthly,at}], quizStreak:{lastWeek,count}, weeklyPicks:{week:[ids]}}`. **주간 내 기록 리포트** — 내가 찜·봤어요 한 작품(＋기존 `gr-ott:wishlist`·`gr-ott:watched` 읽기) 중 이번 주 WoW 변동이 있으면 `내 찜/시청작 중 N편이 순위 변동!` + 상위 3편(`▲ 지구마불 세계여행 +2` · GenRank 링크), 없으면 `이번 주 찜한 작품 변동 0편 · 매주 월요일 06:00 자동 비교`. **부록 AI 반전 퀴즈** 3문항을 모두 「답 보기」하면 `quizStreak` +1(이어서면 +1 · 끊기면 1부터) → `🔥 4주 연속` 배지 · 아직 안 풀었으면 `이번 주 퀴즈 풀러 가기 →` 1탭 점프(`#quiz`).
4. **검증·회귀** — `verify_play.py` 37,416/0 · `audit_v15.py` 233/233 · `audit_v13.py` 699/699(v14.1 OG·메타 `?v=14` 포함 회귀 0) · `verify_receipt.py` 195,829/0 · insights 57/0 · viral 61/0 · 캡처 7장 육안 검수 · 라이브 HTTP/2 200.


## v14.0 현황 (2027-01-01 · 커밋 `dc9119f`)

- **커밋**: `dc9119f0afdb16a318320416f1d23d701617afba` (short `dc9119f`, 이전 `6450643` = v13.4 라이브 캡처·문서) — https://github.com/layr8x/genrank-ott/commit/dc9119f0afdb16a318320416f1d23d701617afba
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP/2 200** · `last-modified 2027-01-01 10:55:55 GMT` · GitHub Actions `Deploy GitHub Pages` run **53128507352** `success` · 라이브 콘솔 오류 0 · 실패 요청 0)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (추적 11파일 `git status --porcelain data .github` 빈 출력). 영상 촬영·YouTube 업로드·contest 제출·`공모전_마스터_대장.md` 수정 없음(지시대로 보류).
- **검증**: `verify_receipt.py` **195,829 checks · discrepancies 0** (129상태 + 해지 시뮬 2,059조합 + 교체·파레토 127조합 + 내 OTT 변동 + 저장 비교 16,641쌍 + 텍스트 영수증 + .ics RFC 5545 + **겹침(중복 구독) 120상태 + 교체 비교 4지표 + D-day 10경계 + OTT별 체크리스트/점검일 v2 상태기계 10단계 + v1 마이그레이션 10케이스** — naive·Node(`receipt.js`) 삼중 검산) · `verify_insights.py` 57/0 · `verify_viral.py` 61/0 · `audit_v13.py` **695/695** (v13.4 551 유지 + v14 144) · GenRank 링크 86/86 HTTP 200 · 공식 해지 안내 링크 7곳 `docs/screenshots/v14-link-check.json`.
- **캡처(라이브, 전수 육안 검수)**: `docs/screenshots/v14-first-1440.png` · `v14-first-1280.png` · `v14-first-1024.png` · `v14-first-390.png` · `v14-first-320.png` · `v14-replace-compare.png` · `v14-overlap-2ott.png` · `v14-action-tools-1440.png` · `v14-action-tools-390.png` · `v14-error-fallback.png` · `v14-weekly-meta.png`.
- **시연 영상**: v14.0 60초 영상은 **아직 촬영·업로드하지 않음**(사용자 지시 — 제출·영상 보류). 이전 공개 영상은 v8 데모 https://youtu.be/U5lJH3uP2yw (v8 UI 기준).
- **제출**: `genrank.com/ko-kr/contest` 는 **아직 제출하지 않음**(사용자 지시).

### v14.0 핵심 변경 (공식 8항목 만점 갭 전수 감사 → 5축 수리)

1. **독창성 — 중복 구독(겹침) 1줄** — 2곳 이상 고르면 합계 아래 `중복 구독 · 겹침 9편(AI 1위 2편) — 실질 순증 8편`(넷플릭스+티빙) / `2곳 합계 · 겹침 0편 — 실질 순증 0편`(티빙+디즈니+). 겹침 = 2곳 이상에서 볼 수 있는 작품 수(distinct · `data-rcpt-overlap[data-dup]`) · 실질 순증 = 합집합 − 가장 넓은 단일 OTT · `title` 에 합집합·중복 슬롯·단일 최대 계산 근거. 해지 시뮬 중엔 숨김. **120상태 Python↔naive↔JS 삼중 검산**.
2. **독창성·데이터 새 쓰임 — 교체 비교 1탭** — 파레토 알약 옆 같은 줄 `교체 비교 · 현재 vs 넷플릭스`(닫힘 높이 0) → 누르면 알약 줄 전체 폭 패널: **연 비용 ₩150,000 → ₩84,000 −₩66,000 · 편당 가격 ₩735 → ₩280 −₩455 · AI 1위 3/9 → 7/9 +4편 · 전체 편수 17/44 → 25/44 +8편**. 120상태 전수 독립 재계산 일치. 교체 처방 없는 상태(파레토 최적·구독 없음·빈 상태)엔 없음.
3. **사용자와 문제 — OTT별 체크리스트 · OTT별 점검일 · 점검 D-day 배지** — `localStorage gr-ott:cancel_check_v2` `{version:2, otts:{<OTT>:{checks, date}}}`. v13.4 전역 키 `gr-ott:cancel_check` 는 첫 대상 OTT 로 1회 마이그레이션(원본 보존). 대상 2곳 이상이면 도구 머리에 **OTT별 알약** — 체크·점검일이 OTT 마다 따로 저장. 점검일을 바꾸면 그 OTT 점검일로 즉시 저장되고 **D-day 배지**가 첫 화면 WoW 줄(`↻ 매주 월요일 06:00 자동 갱신 · 점검 D-3`)과 도구 머리(`내 점검일 D-4 · 1월 5일 점검 예정 · (화) 09:00 KST`)에 표시(저장 전에는 다음 월요일 기본 점검일 `다음 점검일 D-3`). 「이번 주 내 OTT 변동」 + 「매주 월요일 06:00 자동 갱신」 + 「점검 D-3」 이 첫 화면 한 줄에 이어진다.
4. **디자인과 만듦새 — 「울려요」 외톨이 줄바꿈 제거 · 5해상도 폴드 · 첫 화면 WCAG AA** — 도구 각주 재작성(1440 1줄 · 390/320 균형 2줄 · `text-wrap: pretty` · 마지막 줄 ≥ 박스 32%). 폴드 실측 — **1440×900** 영수증 847 · 알약 884 ≤ 900 / **1280×800** 731 · 764 / **1024×768** 726 · 759 / **390×844** 788 · 824 (하단 여유 **20px**) / **320×720** 영수증 718 ≤ 720 · 알약 줄은 폴드 아래 온전히. 첫 화면 전체 WCAG AA 대비 0건 미달 · 금액·숫자 자간 양수 · `:focus-visible` outline(교체 비교 알약 · OTT별 알약).
5. **안정성 — 오류·오프라인·저장 차단 폴백 감사** — localStorage 차단(프라이빗 모드)에서도 첫 화면·선택·계산·도구 체크가 메모리로 동작(오류 경계 0) · `assets/freshness.json` fetch 실패 → 한국어 안내 + `[다시 시도]` → 정상 확인 · 오프라인 선택·계산 동작 · JS 번들 차단(오프라인 첫 로드)에서도 SSR 첫 화면 그대로 · 기준일 +10일 초과 시에만 `데이터가 20일 지났어요` 경고(정상이면 숨김) · GenRank 링크 86/86 · JSON-LD·robots·sitemap 70.
6. **v13.4 유지(회귀 0)** — 해지 실행 도구(체크리스트 4 · 공식 링크 7곳 · 텍스트 영수증 · .ics RFC 5545 · 시뮬 자동 펼침) · 예시 문구 · 「7곳 최저 유료」 1줄 · 지구마불 행 강조 · 부록 4탭 아이보리 톤 · 저장 상태·비교 띠 · 원클릭 해지 시뮬레이터 · 127조합 교체 처방 · 파레토 6단계.

## v13.4 현황 (2027-01-01 · 커밋 `f059bb1`)

- **커밋**: `f059bb1b6cfcd6ee01c5c5438903a74d1e40ce6e` (short `f059bb1`, 이전 `874f04f` = v13.3 라이브 캡처·문서) — https://github.com/layr8x/genrank-ott/commit/f059bb1b6cfcd6ee01c5c5438903a74d1e40ce6e
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP/2 200** · `last-modified 2027-01-01 07:47:32 GMT` · GitHub Actions `Deploy GitHub Pages` run **53108892438** `success` · 라이브 콘솔 오류 0 · 실패 요청 0)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (추적 11파일 MD5 HEAD와 전부 동일 · `git status --porcelain data .github` 빈 출력) · 사진 저장/공유 PNG·`download` 속성·canvas **0건**
- **검증**: `verify_receipt.py` **194,490 checks · discrepancies 0** (129상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + 텍스트 영수증 128상태 + .ics RFC 5545 파싱 4케이스 + 기본 점검일·날짜 정규화 + Python↔naive↔Node(receipt.js) 삼중 검산) · `verify_insights.py` **57/0** · `verify_viral.py` **61/0** · `audit_v13.py` **551/551** (v13.3 464항목 전부 유지 + v13.4 신규 87항목) · `web/ npm run build` + `python3 scripts/build_site.py` 성공(HTML 70쪽 · sitemap 70)
- **시연 영상**: v13.4 60초 영상은 **아직 촬영·업로드하지 않음**(사용자 지시 — 제출·영상 보류). 이전 공개 영상은 v8 데모 https://youtu.be/U5lJH3uP2yw (v8 UI 기준).
- **제출**: `genrank.com/ko-kr/contest` 는 **아직 제출하지 않음**(사용자 지시 — 승인 전 제출 금지).

### v13.4 핵심 변경 (행동 도구 · 문구 · 마감 보강 — 자체 모의채점 약점 3곳 전부)

1. **① 해지 실행 도구 — 「해지해 보기」 다음에 실제 해지를 끝까지 실행하게 돕는 컴팩트 도구** (영수증 바닥 `[이 판정 링크 복사]` 옆 **접이식 `<details data-rcpt-tools>`**, 같은 줄·같은 높이를 반씩 나눠 **첫 화면 높이 변화 0** — 닫힘 높이 1440 = 36px · 1280/1024 = 32px · 390 = 36px · 320 = 30px, 복사 버튼과 top/bottom 일치. 펼치면 감열지 안에서 액션 줄 전체 폭(520px 종이 안 476px)으로 흐른다)
   - **해지 전 확인 체크리스트 4항목** — ① 시청 중인 작품·남은 회차 마무리(다운로드해 둔 콘텐츠 포함) ② 다음 결제일 확인(결제일 전에 해지하면 다음 달 청구가 없어요) ③ 프로필·시청 기록·찜 목록 백업(재가입하면 초기화될 수 있어요) ④ 연간 약정·할인 위약금 확인. 체크할 때마다 **확인 n/4** · `localStorage gr-ott:cancel_check` 유지(새로고침 복원) · 체크한 줄은 취소선.
   - **공식 해지 안내 링크 7곳 (2027-01-01 직접 열어 확인한 공식 도메인 URL 만 — 추정 URL 0)** — 넷플릭스 `help.netflix.com/ko/node/407` · 티빙 `www.tving.com/help/notice/137039` · 쿠팡플레이 `news.coupang.com/archives/64216/` · 웨이브 `www.wavve.com/customer/faq?faqId=3872` · 디즈니+ `help.disneyplus.com/ko/article/disneyplus-cancel` · 왓챠 `help.watcha.com/hc/ko/articles/31326576396825` · 라프텔 `help.laftel.net/hc/ko/articles/6011133529231`. 확인 기록 `docs/screenshots/v134-link-check.json` (curl/브라우저 200 · Cloudflare·Akamai 봇 차단 3곳은 실제 브라우저 200·본문 확인).
   - **「이 판정 텍스트로 복사」** — 단톡방·메모에 붙여넣기 좋은 **7줄 요약 영수증**: `내 OTT 해지 영수증 · GenRank.com 2026-53주` / `현재 조합: 티빙 + 디즈니+ (월 ₩12,500 · 연 ₩150,000)` / `판정: 연 ₩84,000 낭비` / `처방: 디즈니+는 AI 추천 0편 — 해지하면 연 ₩84,000 절약` / `교체 처방: 티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편` / `출처: GenRank.com 2026-53주 · https://www.genrank.com/ko-kr` / `내 영수증: https://layr8x.github.io/genrank-ott/?ott=tving,disneyplus`. 해지 시뮬 중에는 `해지 시뮬: 디즈니+를 해지하면 연 ₩84,000 절약 · 잃는 AI 1위 0편(없음) · 전체 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000` 줄이 들어가고 교체 처방 줄은 빠진다.
   - **「캘린더 알림 .ics」** — RFC 5545 `BEGIN:VCALENDAR`~`END:VCALENDAR` · `VERSION:2.0` · `PRODID:-//GenRank OTT//Cancel Check//KO` · `VTIMEZONE Asia/Seoul(+0900)` · `VEVENT`(UID `genrank-ott-cancel-YYYYMMDD-<대상>@layr8x.github.io` · DTSTAMP UTC · `DTSTART;TZID=Asia/Seoul:YYYYMMDDT090000` · `DTEND;TZID=Asia/Seoul:YYYYMMDDT093000` · SUMMARY `OTT 해지 점검 — 디즈니+` · DESCRIPTION = 텍스트 영수증 + 공식 안내 URL + 점검일 안내 · URL `https://www.genrank.com/ko-kr` · `VALARM ACTION:DISPLAY TRIGGER:PT0S`) · 75옥텟 줄 접기 · CRLF. **기본 점검일 = 다음 월요일 09:00 KST**(2027-01-01 금요일 기준 2027-01-04 — KST 자정 경계까지 검산), 날짜 입력으로 지정일 변경(2027-02-01 → `DTSTART 20270201T090000` · UID·파일명 `genrank-ott-cancel-check-2027-02-01.ics` 반영). Blob 다운로드 — DOM 에 `[download]`·canvas 0건(임시 앵커 즉시 회수). **실제 내려받은 파일을 RFC 5545 파서로 되읽어 검증 PASS**.
   - **대상 판정** — 시뮬 중이면 그 해지 대상(디즈니+), 아니면 AI 추천 0편(낭비) OTT(디즈니+), 둘 다 없으면 현재 조합(교체 적용 뒤 넷플릭스 단독 → 넷플릭스 고객센터 링크). **[해지해 보기] 를 누르면 도구가 자동으로 펼쳐진다**. 구독 없음·빈 상태에는 도구 없음.
2. **② 첫 화면 예시 문구 — 「예시 미리보기 — 저장 안 함」 → 「예시 조합 티빙+디즈니+ · 내 OTT를 고르면 자동 저장」** — 실제 동작 그대로(예시 조합은 localStorage 에 쓰지 않고, OTT를 1곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장). `title` 로 「예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다」를 붙이고, 부정 문구 「저장 안 함」·「예시 미리보기」는 화면·SSR 에서 제거(390·320 모두 1줄 유지).
3. **③ 잔여 미세 흠 2곳**
   - **부록 주간 탭 「이번 주 한눈에」 요금 기준일 칸** — `2027-01-01` 옆에서 `7곳 최저` / `유료` 로 쪼개지던 것을 값 아래 자기 줄 · `white-space: nowrap` 으로 **「7곳 최저 유료」 1줄**(상자 1개 · 높이 12.8px · 넘침 0 — 1440·1280·390).
   - **모바일 `390×844` 하단 여유 8px → 20px** — 영수증 세로 여백만 12px 조임(상단 패딩 4→2 · ott 머리 2→1 · rcpt 여백 3→2 · 종이 패딩 10/9→9/8 · 상태 띠 4→3 · 점선 룰 3→2px×3) — 자간·금액·38px 터치 버튼·자동 갱신 배지는 그대로. 파레토 알약 bottom **836 → 824** (slack **20px**). 1440×900(알약 871) · 1280×800(750) · 1024×768(745) · 320×720(영수증 709 · 알약 721~751 폴드 아래) 전부 PASS 유지.
4. **v13.3·v13.2·v13.1 유지** — 지구마불 행 강조·전체 변동 목록 16편 · 3해상도 폴드 · 모바일 자동 갱신 상시 · 부록 4탭 아이보리 톤(WCAG AA) · 금액 자간 양수(≥0.008em · tabular-nums) · 저장 상태·비교 띠 · 교체 처방 127조합 · 파레토 6단계 · 해지 절약 우선 · 5해상도 첫 화면 폴드.

## v13.3 현황 (2027-01-01 · 커밋 `5273b00`)

- **커밋**: `5273b00323b3c6c2212a87d009e34ba074600b45` (short `5273b00`, 이전 `eef35e5` = v13.2 저장 비교 띠 띄어쓰기) — https://github.com/layr8x/genrank-ott/commit/5273b00323b3c6c2212a87d009e34ba074600b45
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP/2 200** · `last-modified 2027-01-01 07:07:04 GMT` · GitHub Actions `Deploy GitHub Pages` run **53104677891** `success` · 라이브 콘솔 오류 0 · 실패 요청 0)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (`git status --porcelain data .github` 빈 출력 · `data/dataset.json` md5 `c8ae28da…` · `weekly_refresh.yml` md5 `139ccf11…` 동일) · 사진 저장/공유 PNG 버튼 **0건**
- **검증**: `verify_receipt.py` **192,800 checks · discrepancies 0** (129개 상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + 내 OTT 변동 129상태 + 저장 스냅샷 비교 16,641쌍 + v13.3 WoW 전체 변동 16편·대표 이동 3작품 — Python·독립 naive·Node(receipt.js) 삼중 검산) · `verify_insights.py` **57/0** · `verify_viral.py` **61/0** (전체 변동 목록 16편 naive 100% 일치 · Python↔Node 전체 JSON 동일 · SSR) · `audit_v13.py` **464/464** (6해상도 넘침 0 · JS 오류 0 · 지구마불 행 자동 펼침·강조·화면 안 · 1280×800/1024×768/320×720 첫 화면 폴드 · 모바일 자동 갱신 · 부록 아이보리 톤·WCAG AA 미달 0 · 금액 자간 전수) · `web/ npm run build` + `python3 scripts/build_site.py` 성공(HTML 70쪽 · sitemap 70)
- **시연 영상**: v13.3 60초 영상은 **아직 촬영·업로드하지 않음**(사용자 지시 — 제출·영상 보류). 이전 공개 영상은 v8 데모 https://youtu.be/U5lJH3uP2yw (v8 UI 기준).
- **제출**: `genrank.com/ko-kr/contest` 는 **아직 제출하지 않음**(사용자 지시 — 승인 전 제출 금지).

### v13.3 핵심 변경 (남은 흠 4건 + 금액 자간 전수 수리)

1. **① 「지구마불 세계여행」 WoW 행 강조 누락 해결** — 영수증 「이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2」의 대표 이동 작품이 WoW TOP3 밖(전체 상승 4번째)이라 클릭해도 강조할 행이 없었다. 부록 WoW 보드에 **「전체 변동 목록」**(접힘 `<details data-wow-all>` · 상승 9편 · 하락 7편 = **16편** · TOP3 밖 변동작까지 전부)을 추가하고, 띠 클릭 시 **자동 펼침 → 해당 행으로 스크롤 → 지속 강조 `is-jump`(금색 테두리 #8A5A00 · 호박색 배경 #F6E3AE) + 깜빡임 `is-flash`**. 지구마불 세계여행 = 리얼리티 TV · 지난주 7위 → 이번 주 5위 · ▲ 2 (실측 그대로, 수치 꾸밈 0). TOP3(`data-wow` 상승 3 · 하락 3)는 그대로 — 전체 목록 행은 `data-wow-all-row`·`data-dir` 로 분리. `viral.py`·`viral.js` 에 `all_ups`·`all_downs`, SSR `wow_ssr`·React `WowBoard`·`enhance.js initReceiptWow` 동기화.
2. **② 중간·초소형 해상도 폴드 대응** — **1280×800**(영수증 bottom 718 · 파레토 알약 750 ≤ 800) · **1024×768**(713 · 745 ≤ 768) · **320×720**(709 ≤ 720 · 알약은 폴드 아래 721~751)에서 **영수증 전체(헤드라인·3칸 스트립·품목·합계·처방·교체 처방·바코드·출처·복사 버튼·각주)가 첫 화면 폴드 안**에 들어오고, **폴드 선이 영수증 안 어떤 요소도 가로지르지 않는다**(가로지름 0). 미디어 쿼리: 낮은 데스크톱 `(min-width:768px) and (max-height:860px)` · 초소형·짧은 화면 `(max-width:360px) and (max-height:740px)`. **1440×900 은 v13.2 와 동일한 y(영수증 834 · 알약 871)** · **390×844 는 영수증 797 · 알약 836 ≤ 844** 로 기존 폴드 유지.
3. **③ 변동 있을 때 모바일 「↻ 매주 월요일 06:00 자동 갱신」 상시 표시** — 변동 4편 상태에서 숨기던 `display:none` 규칙을 없애고, 모바일에서 변동 문장 아래 **자기 줄의 8px 배지**로 항상 보인다(390×844·320×720 — 줄바꿈·넘침·겹침 0, 영수증 폭 안).
4. **④ 부록 4탭 안쪽 톤을 영수증 톤과 통일** — 부록을 펼치면(`#appendix.is-open`) 배경이 상단 영수증과 같은 **아이보리 감열지 #F3EFE6**(미세 그레인), 글자 **잉크 #141416**, 카드 #FBF8F1 + 잉크 헤어라인, 강조 **금색 #8A5A00** · 경고 #B3261E · 성공 #14603A. Astryx 토큰(`--color-*`·`--surface-*`·`--hairline`·`--heat-*`)까지 `#appendix.is-open [data-astryx-theme]` 에서 재지정해 **순위 그리드(1위 9편·전체 44편·하나만 더)·AI 편향 표·히트맵·질문 보드·반전 퀴즈·WoW·데이터 출처 Q&A** 전부 같은 종이 위에 인쇄된 감각으로 통일(히트맵 램프도 아이보리용 4단 #EFE3C6→#C1913F). **4탭 모든 텍스트 WCAG AA(4.5:1 · 큰 글씨 3:1) 미달 0건**을 audit 이 전수 검사. 부록 외 다른 페이지(서브페이지) 스타일 변경 0 — 모든 규칙이 `#appendix` 스코프.
5. **⑤ 금액(₩) 자간 전수 수리** — 금액이 찍히는 모든 셀렉터에서 음수 letter-spacing 을 제거하고 **양수 자간(0.01~0.03em) + tabular-nums** 로 통일. 실측(1440×900 computed): 헤드라인 `₩84,000` **−0.060em(−2.78px) → +0.030em(+1.39px)** · `연`/`낭비` −0.020/−0.035em → +0.012em · 3칸 스트립 `₩735` −0.035em → +0.020em · 품목 월 요금 `₩5,500` −0.010em → +0.020em(+ `/월` 2px 간격) · 합계 `₩12,500`/`₩150,000` −0.020em → +0.020em · 처방 문장 letter-spacing 0 → +0.012em · 교체 처방 `연 ₩66,000 절약` −0.010em → +0.012em · 해지 시뮬 `₩84,000` −0.050em → +0.030em · `월 ₩5,500 · 연 ₩66,000` −0.005em → +0.012em · 파레토 단계 `₩5,500~₩25,900` −0.010em → +0.020em · 해지 절약 우선 −0.010em → +0.012em · 저장 비교 줄 0 → +0.015em(word-spacing 0.20em) · 모바일·320 모두 한 줄 유지·넘침 0. 부록 숫자(이번 주 한눈에 12.4년·16편·2027-01-01 −0.030em → +0.020em · 반전 퀴즈 답 27.6년 전 −0.040em → +0.020em · WoW 순위/변동 · 편향 표 % · 히트맵 +0.015em)도 양수화. 실측표 `docs/screenshots/v133-amount-metrics-before.json` / `-after.json`, 200% 확대 크롭 `docs/screenshots/v133-amount-zoom-before-*.png` / `-after-*.png` (21쌍).
6. **v13.2 유지** — 저장 상태·지난주 대비 변동 띠(예시 미리보기 저장 안 함 · 실제 선택 `gr-ott:last_receipt` 비교) · 원클릭 해지 시뮬레이터 · 127조합 교체 처방 · 파레토 6단계 · 해지 절약 우선 · 부록 4탭 · 정체성 「OTT 구독 해지·교체 영수증 시뮬레이터」 · 정적 HTML 70쪽.

### v13.2 핵심 변경 (v13.3 에서도 유지 — 회귀 없음)

1. **`+3.3` 사용자와 문제 — 「저장 항목·새 주 결과로 다시 올 이유」 정면 해결: 영수증 머리 「저장 상태 & 지난주 대비 변동」 띠** — `scripts/receipt.py status_html` · `web/src/HeroApp.jsx StatusBand`. 영수증 헤더 바로 아래 2줄 띠.
   - **내 구독 저장 상태** — 실제 선택(`demo=false`)이면 **`✓ 이 브라우저에 저장됨`** + 직전 판정 스냅샷 `localStorage gr-ott:last_receipt`(월 요금·연 낭비액·커버 수·요약)과 비교한 1줄. 조합을 바꾸면 **`지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적`**, 재방문하면 **`지난번과 같은 판정 — 연 ₩0 최적 · 17편`**, 같은 요약이지만 커버가 바뀌면 `지난번 연 ₩0 최적 (커버 17편) → 지금 33편`. 첫 실제 선택에는 `조합을 바꾸면 지난 판정과 비교해 드려요`. 첫 방문 예시는 **`예시 미리보기 · 저장 안 함`**(localStorage 0바이트).
   - **지난주 대비 내 OTT 변동 (WoW 실측 연동)** — `data/dataset.json`의 `categories[].top[].previous_rank` 실측을 `viral.py`와 같은 규칙(플랫폼명 1건 제외, 실제 작품 39편 추적)으로 읽어 현재 선택된 OTT에서 볼 수 있는 작품만 센다. 변동 있으면 **`이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2`**(넷플릭스 단독 `10편 순위 이동 · ▲ 슈츠 +202`), 없으면 정직하게 **`이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신`**. 누르면 부록 주간 변동 탭 `#wow`로 이동하고 대표 이동 작품 행을 강조(예: 슈츠).
   - 검증: Python(`scripts/receipt.py`) ↔ JS(`web/src/receipt.js`) **129개 상태 전체 삼중 검산** — `my_wow` 129 · `snapshot` 129 · `compareSnapshot` **129×129 = 16,641쌍** 모두 `discrepancies 0`(변동 있는 상태 120 · 0편 9상태 · 첫 저장/같은 판정/다름 3종).
2. **`+2.5` 독창성 — 「흔한 순위표·AI 편향 비교」 오독 원천 차단: 정체성 100% 「OTT 구독 해지·교체 영수증 시뮬레이터」** — `<title>` `내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터 · AI 6곳 1위 9편 · GenRank.com 2026년 53주차` · meta description 첫 문장 · `og:site_name` · 헤더 워드마크 `OTT 해지 영수증` · 영수증 머리 `OTT 구독 해지·교체 영수증 시뮬레이터` · favicon `<title>` 까지 동일. 하단 접이식 부록은 **「판정 근거 데이터 (심사·검증용 원본)」** · eyebrow `부록 — 원본 검증용` · 요약 `영수증 숫자의 감사 근거 — 1위 9편 → 전체 44편 커버 원천 · AI 6곳 산출 내역 · 주간 변동 데이터(WoW) 16편 · 데이터 출처·API — 4개 탭` · 탭 **`01 판정 근거 44편 (영수증 커버 원천)` · `02 AI 6곳 산출 내역` · `03 주간 변동 데이터 (WoW)` · `04 데이터 출처 · API`** 로 다듬어, 부록이 "영수증 숫자의 감사 근거"임이 1초에 읽히게 했다. 탭 기능·DOM·정적 HTML 70쪽·`GenRank 원문 ↗` 딥링크·SEO·감사 스크립트는 100% 보존.
3. **`v13.1` 미세 흠 청소 + 폴드/가독성 강화**
   - **`전체 7곳` 상태** — 교체 처방도 파레토 최적도 아닌 상태(전체 7곳 · 넷플릭스+티빙+웨이브+디즈니++왓챠, 127조합 중 2개)에 빈칸 대신 **`해지 절약 우선`** 요약 배지를 rx 처방과 맞물리게 표시: 전체 7곳 **`쿠팡플레이·디즈니+·라프텔 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩297,480 절약`**, 5곳 `디즈니+ 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩84,000 절약`(단순 해지 부분집합 중 최고 절약 1개, 연 절약액 → 추가 커버 → AI 1위 → 적은 OTT 수 → 낮은 요금 순).
   - **파레토 첫 단계 `₩0` 라벨 명확화** — 체인과 카드에서 무료는 **`무료 AI 1위 1편` / `전체 0/44편`**, 유료 5단계는 전부 **`전체 N/44편` / `AI 1위 N/9`** 로 지표를 분리(`₩0 무료 AI 1위 1편 → ₩5,500 전체 17/44편 → ₩7,000 전체 25/44편 → ₩12,500 전체 33/44편 → ₩18,000 전체 35/44편 → ₩25,900 전체 36/44편`).
   - **해지 시뮬 활성 시 중복 제거** — 시뮬 띠가 뜨는 동안에는 교체 처방 블록·`동일 예산 최강 조합 ✓`·`해지 절약 우선` 안내를 숨긴다([원래대로] 누르면 복귀).
   - **폴드 수납 유지** — 저장·변동 띠(+15px)·교체 처방·해지 절약 우선이 들어와도 **1440×900 · 390×844 첫 화면 폴드 안에 영수증 전체 + 파레토 알약**이 들어온다(영수증 bottom 834 · 알약 871 ≤ 900 / 모바일 bottom 784 · 알약 823 ≤ 844 · 부록 top 904/848 로 폴드 아래). 모바일 fine 각주는 8.5px 유지. 모바일에서는 변동이 있을 때 띠의 `↻ 매주 월요일 06:00 자동 갱신`을 숨겨 1줄 유지(0편일 때는 그 문구가 본문).
   - **`GenRank.com` 근거 링크 재확인** — 영수증 출처 `GenRank.com 2026-53주 ↗` = `https://www.genrank.com/ko-kr`, 2027-01-01 HTTP 200(`verify_genrank_links.py` 86/86 HTTP 200 · `/ko-kr` 195 refs).

### v13.1 유지 기능 (회귀 없음 — audit_v13 464/464)

- **127조합 자동 교체 처방** — `디즈니+ → 티빙`(연 ₩18,000 절약 · +17편 · AI 1위 +3편) · `티빙+디즈니+ → 넷플릭스`(연 ₩66,000 절약 · +8편 · AI 1위 +4편) · `왓챠 → 넷플릭스`(연 ₩10,800 절약 · +8편 · AI 1위 +3편) · `웨이브 → 티빙`(요금 그대로 · +8편 · AI 1위 +1편) + **[이 조합 적용하기]** 1탭. 파레토 최적 5개(넷플릭스·티빙·넷플릭스+티빙·넷플릭스+티빙+웨이브·넷플릭스+티빙+웨이브+왓챠)는 **`동일 예산 최강 조합 ✓`**.
- **원클릭 해지 시뮬레이터** — [해지해 보기] → **연 ₩84,000 절약 · 잃는 AI 1위 0편 · 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000**(디즈니+) / **잃는 AI 1위 7편 — 갯마을 차차차 · Breaking Bad 외 5편 · 25편 → 0편 (-25편)**(넷플릭스) + [원래대로]·[이 조합으로 확정].
- **파레토 최적 조합 6단계** · **공짜 점수 2개**(출처 실제 링크 · `AI 6곳` 키워드) · **부록 4탭**.

---

## 1. 작품 이름

| 입력란 | 값 |
|---|---|
| **작품 이름** | `내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터` |
| (짧은 이름 — 상단 바 워드마크) | `OTT 해지 영수증` |
| (부제 — 서비스 이름) | `OTT 구독 해지·교체 영수증 시뮬레이터` |

## 2. 한 줄 요약

**기본 (한 문장)**
> GenRank.com 한국어 지수에서 AI 6곳이 1위로 뽑은 9편(전체 44편)을 내 OTT와 겹쳐, 구독을 해지·교체하기 직전 30초에 연 낭비액·편당 가격·교체 처방을 감열지 영수증으로 뽑아 주고, 지난 판정과 지난주 대비 내 OTT 순위 변동까지 영수증 머리에 찍어 주는 정적 웹 서비스.

**짧은 버전 (30자 안팎)**
> 내 OTT 해지 영수증 — AI 6곳 1위 9편, 내 OTT에서 몇 편 보나?

## 3. 제출 폼에 입력할 값 (v13.4)

| 필드 | 입력 값 |
|---|---|
| 작품 이름 | `내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터` |
| GitHub 커밋 주소 | `https://github.com/layr8x/genrank-ott/commit/f059bb1b6cfcd6ee01c5c5438903a74d1e40ce6e` (v13.4 기능 커밋 — 문서·캡처 갱신 커밋이 뒤에 붙으면 그 최신 커밋으로 대체 가능) |
| 배포 주소 | `https://layr8x.github.io/genrank-ott/` |
| 시연 영상 | `https://youtu.be/U5lJH3uP2yw` (v8 기존 영상) — **v13.4 새 영상은 미촬영(사용자 지시로 보류) · 링크 확정 후 교체** |
| 설명 (≤2,000자) | `docs/demo/_form_desc.txt` — **1,995 / 2,000자** (v13.4 문안) |
| AI 도구·자료 (≤500자) | `docs/demo/_form_tools.txt` — **498 / 500자** (v13.4) |

`_form_desc.txt` 요지(v13.4): 첫 화면 영수증 · 예시 조합(내 OTT를 고르면 자동 저장) · 저장 상태·지난주 대비 변동 띠(「✓ 이 브라우저에 저장됨 · 지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」 · 「이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2」 · 0편이면 「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」) · [해지해 보기] 원클릭 해지 시뮬 · **해지 실행 도구(체크리스트 4 · 공식 해지 안내 링크 7곳 · 이 판정 텍스트로 복사 · 캘린더 알림 .ics)** · [교체 처방] 127조합 전수 실측 + 전체 7곳 「해지 절약 우선」 · 파레토 최적 조합 6단계(무료 AI 1위 1편 vs 전체 N/44편) · 부록 「판정 근거 데이터 (심사·검증용 원본)」 4탭 · GenRank.com API 경로 · 실행·검증 수치.

## 4. 사용한 GenRank.com API 경로 (`scripts/fetch_genrank.py` 기준)

베이스 **`https://www.genrank.com/api/v2`** — 전부 `GET`, `language=ko`. 호출은 빌드할 때 Python으로만 하고 브라우저는 GenRank.com을 부르지 않는다(키 노출 0). 수집 주기 매주 월요일 06:00 KST — `.github/workflows/weekly_refresh.yml`(`cron: "0 21 * * 0"` UTC)이 `/runs`로 새 주를 확인하고 아래 경로를 다시 읽어 `data/snapshots/` → `data/dataset.json` → `scripts/build_site.py` → GitHub Pages 자동 배포.

| 메서드 · 경로 | 용도 | 결과가 쓰이는 곳 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주 측정이 `completed` 인지 확인 | `meta.week_start` |
| `GET /models?language=ko&scope=national` | AI 6곳 측정 패널 이름·가중치 | 편향 지수 표·히트맵 열 |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 9개 분야 1~5위 + 지난주 순위(`previous_rank`) | 홈 1위 9편(부록 ①) · 전체 44편 · **영수증 「이번 주 내 OTT 변동」** · WoW 급변 보드 · 분야·OTT·작품 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 분야별 질문 목록 | 부록 ② AI 6곳 산출 내역 — 질문 8개 보드 |
| `GET /questions/{slug}/results?language=ko` | 질문별 상위 3편 · 답변에 나온 작품 수 | K-드라마 질문 8개 · `/q/` 페이지 |
| `GET /categories/{key}/matrix?language=ko&limit=10` | K-드라마 상위 10편 × AI 6곳 언급 수 | AI 비교 히트맵 · AI 사각지대 진단 · 반전 퀴즈 2 |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 분야 key 확인 | 터미널 출력 전용 |

`{key}` 9개 — `content-tv-kdramas` · `content-tv-drama` · `content-tv-comedy` · `content-tv-jdramas` · `content-tv-anime` · `content-tv-reality` · `content-tv-talk` · `content-tv-docseries` · `content-tv-variety`. 근거 원문 링크: `https://www.genrank.com/ko-kr/c/{key}` · `https://www.genrank.com/ko-kr/e/{slug}` · 영수증 출처 `https://www.genrank.com/ko-kr`.

## 5. 로컬 실행·검증 (README 최상단과 같은 명령어)

```bash
git clone https://github.com/layr8x/genrank-ott.git && cd genrank-ott
python3 -m http.server 8000          # http://localhost:8000 — 사이트 자체는 의존성 0
npm --prefix web run build           # (Node) React+Astryx 번들 → assets/bundle/
python3 scripts/build_site.py        # dataset.json → HTML 70쪽 + og/*.png + sitemap
python3 scripts/verify_receipt.py    # 194,490 checks · 0 — 영수증 129상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + 내 OTT 변동 129상태 + 저장 비교 16,641쌍 + 텍스트 영수증 128상태 + .ics RFC 5545 파싱·기본 점검일 삼중 검산
python3 scripts/verify_insights.py   # 57 checks · 0
python3 scripts/verify_viral.py      # 61 checks · 0 — 반전 퀴즈·WoW 전체 변동 목록 16편 Python↔JS
python3 scripts/audit_v13.py         # 551/551 — v13.3 464 유지 + 해지 실행 도구(체크리스트·링크·텍스트 복사·.ics 파싱·시뮬 자동 펼침)·예시 문구·「7곳 최저 유료」 1줄·390 하단 여유 20px (playwright)
python3 scripts/measure_amounts.py --tag after  # 금액 자간 실측표+200% 크롭
curl -sI https://layr8x.github.io/genrank-ott/ | head -1   # 배포 확인 → HTTP/2 200
```

## 6. 캡처 (`docs/screenshots/`, v13.3 라이브 재촬영 · `read_file` 육안 검수)

- **v13.4 라이브 캡처**: `v134-first-1440.png`(1440×900 · 「예시 조합 · 내 OTT를 고르면 자동 저장」 + [이 판정 링크 복사][해지 실행 도구] 한 줄) · `v134-first-1280.png`(1280×800) · `v134-first-1024.png`(1024×768) · `v134-first-390.png`(390×844 · 하단 여유 20px) · `v134-first-320.png`(320×720) · `v134-action-tools.png`(해지 실행 도구 펼침 — 체크리스트 확인 2/4 · 공식 안내 링크 · 이 판정 텍스트로 복사 · 점검일 2027-01-04 + 캘린더 알림 .ics) · `v134-weekly-meta.png`(부록 주간 「이번 주 한눈에」 — 2027-01-01 아래 「7곳 최저 유료」 1줄) · `v134-sim-tools.png`(해지해 보기 → 시뮬 띠 + 도구 자동 펼침) · `v134-action-tools-390.png`(모바일 펼침) · `v134-link-check.json`(공식 링크 7곳 확인 기록)
- **v13.3 라이브 캡처**: `v133-first-1440.png`(1440×900) · `v133-first-1280.png`(1280×800) · `v133-first-1024.png`(1024×768) · `v133-first-320.png`(320×720) · `v133-first-390.png`(390×844 · 변동 4편 · 모바일 자동 갱신) · `v133-wow-jump.png`(띠 클릭 → 전체 변동 목록 펼침 · 「지구마불 세계여행」 7→5 +2 행 강조) · `v133-appendix-proof.png`(부록 순위) · `v133-appendix-bias.png`(AI 편향) · `v133-appendix-weekly.png`(WoW) · `v133-appendix-source.png`(출처) · `v133-appendix-weekly-mobile.png`
- **v13.3 금액 자간 200% 크롭**: `v133-amount-zoom-before-*.png` / `v133-amount-zoom-after-*.png` (hero · status · strip · items · totals-rx · sim · pareto · savefirst · m-hero · m-strip · m-totals · m-swap · s-hero · s-strip · s-totals · s-swap · appx-wow · appx-wsum · appx-quiz · appx-bias · appx-source) + 실측표 `v133-amount-metrics-before.json` · `v133-amount-metrics-after.json`
- 이전 첫 화면: `home-desktop.png`(1440×900) · `mobile-receipt.png`(390×844 @2x) · `v13-first-mobile-360.png`(360×800 @2x)
- **저장 상태·지난주 대비 내 OTT 변동 띠**: `v132-saved-compare.png`(티빙+디즈니+ → 디즈니+ 끄기 → 「지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」) · `v132-mobile-saved.png`(모바일 같은 상태) · `v132-wow-zero.png`(쿠팡플레이 단독 → 「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」) · `v132-wow-jump.png`(띠 클릭 → 부록 주간 #wow · 「슈츠」 강조)
- **v13.1 미세 흠 청소**: `v132-savefirst-all7.png`(전체 7곳 「해지 절약 우선」) · `v131-pareto-open-desktop.png` / `v131-pareto-open-mobile.png`(파레토 라벨 — 무료 AI 1위 1편 vs 전체 N/44편) · `v132-sim-pareto-hidden.png`(해지 시뮬 중 파레토 ✓·교체 처방 숨김)
- **부록 「판정 근거 데이터 (심사·검증용 원본)」**: `v132-appendix-head.png` · `v132-appendix-labels.png` · `v13-appendix-proof-desktop.png` · `v13-appendix-bias-desktop.png` · `v13-appendix-weekly-desktop.png` · `v13-appendix-source-desktop.png` · `v13-appendix-proof-mobile.png` · `v13-appendix-weekly-mobile.png` · `v13-drawer-genrank.png`
- 교체 처방·해지 시뮬·영수증 상태: `v131-swap-applied-netflix.png` · `v13-sim-disney-desktop.png` · `v13-sim-disney-mobile.png` · `v13-sim-netflix-desktop.png` · `v13-applied-tving.png` · `receipt-disney-waste.png` · `receipt-tving-disney.png` · `receipt-all7.png` · `v13-none.png` · `receipt-empty.png` · `mobile-receipt-disney.png` · `mobile-receipt-all7.png`
- 감사 리포트: `docs/screenshots/audit-v13-report.json` (version `v13.4` · 551/551) · `docs/screenshots/genrank-link-audit.json` (86/86 HTTP 200 — v13.2 때 측정)

## 7. 제출 이력·점수 (실측 기록)

- 2026-12-31 11:21 v8 최초 제출 → 51.7/80
- 2026-12-31 17:52 v9 재제출(오타 패치) → 53.6/80 (v9 기준 항목: 독창성 1.5 · 데이터의 새 쓰임 4.7 · 사용자와 문제 6.7 · 핵심 기능 9.7 · 디자인 7.3 · 검색 노출 10.0 · GenRank.com 연결 9.2 · 안정성 4.5)
- v13(2027-01-01 03:43 · 커밋 `7318a47`) 배포 — 미제출
- v13.1(2027-01-01 · 커밋 `2e3affe`) 배포 — 미제출(사용자 지시로 제출·영상 보류)
- v13.2(2027-01-01 · 커밋 `5b2fffb`) 배포 — 미제출(사용자 지시로 제출·영상 보류)
- **v13.3(2027-01-01 · 커밋 `5273b00` · Actions 53104677891 success · HTTP/2 200) 배포 — 미제출(사용자 지시로 제출·영상 보류)**
- **v13.4(2027-01-01 · 커밋 `f059bb1` · Actions 53108892438 success · HTTP/2 200) 배포 — 미제출(사용자 지시로 제출·영상 보류)**
- 이전 버전(v10 · v9 · v8)의 긴 문안·기록은 git 히스토리(`git show 9b1edb8:SUBMISSION_COPY.md`)에 그대로 남아 있다.
