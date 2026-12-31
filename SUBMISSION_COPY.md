# 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》 — GenRank.com 개발·영상 공모전 2027 최종 제출 문안 (v10 · 2026-12-31)

> **붙여넣을 곳** https://www.genrank.com/ko-kr/contest → 개발 트랙 → 작품 제출
> **기준 데이터** GenRank.com 한국어 지수 **2026-53주** (에디션 2026-12-27, 방법론 v7.3) — **GenRank API v2 스냅샷**(2026-12-31 확인, `meta.confirmed_at 2026-12-31T00:19:06+09:00`) + **TMDB/JustWatch 국내(KR) OTT 제공 정보**(확인일 2026-12-31, `data/availability.json` `verified_at 2026-12-31`). 이 문서의 모든 수치는 지금 빌드된 `data/dataset.json` · `data/availability.json` 에서 뽑았다.
> **제출 마감** 2027-01-11(월) 23:59 · 결과 발표 2027-01-19(화) · 인기상 집계 2027-01-15(금) 18:00

> 🆕 **v10 — 심사 피드백 3축(안정성·디자인·재방문) 문서·영상 보강 (2026-12-31 · 커밋 `e338795`, 라이브 https://layr8x.github.io/genrank-ott/ HTTP 200 · Deploy GitHub Pages success)**
> - **README 최상단(첫 50줄)** — 라이브 링크 · 여는 순간("새 OTT 결제 직전 30초") · 실제 화면 미리보기 4장(+3장) · **실제 코드 기준 GenRank.com API 경로 표**(베이스 `https://www.genrank.com/api/v2`, `/runs` · `/models` · `/categories/{key}/rankings|questions|matrix` · `/questions/{slug}/results`, 전부 GET · `language=ko`, 매주 월요일 06:00 KST `weekly_refresh.yml` 자동 갱신) · 로컬 실행 명령어(`python3 -m http.server 8000` · `verify_insights.py` 57 checks · `build_dataset.py && build_site.py` · `fetch_genrank.py`) · 다시 찾아오는 이유(`localStorage` `gr-ott:otts` · `gr-ott:watched` · `gr-ott:wishlist` + 주간 자동 갱신) · `출처: GenRank.com`.
> - **실제 화면 캡처를 Git에 포함(`docs/screenshots/`)** — `home-desktop.png`(1440×900) · `ai-blindspot.png`(1440×1447, `03 AI 사각지대 진단` 편향 지수 전체 + 시간 왜곡 카드 + 5편 각주) · `ai-blindspot-time.png`(1440×940) · `ai-blindspot-gap.png`(1440×1025) · `disney-alt.png`(1440×900, 디즈니+만 → 0/9 · 못 봄 8) · `drawer-alt.png`(1440×900, 대안 추천 「핑계고」·「살롱드립」 + `GenRank 원문 ↗` + `검색 열기 ↗` + 봤어요/찜) · `mobile-collapsed.png`(390×844 @2x, 접힌 필터 바 48px). 라이브에서 Playwright로 새로 촬영 · JS 오류 0 · 가로 넘침 0px.
> - **새 60초 시연 영상 v10** — `docs/demo/genrank_v10_demo_1080p.mp4` (1920×1080 · 30fps · H.264 High · 59.5초 · 11,840,626 bytes · md5 `c6b81b9892f7ad3d9af83090deac5454`). 실제 라이브 화면 CDP 녹화 + 화면 아래 132px 전용 자막 밴드(섹션 제목·수치를 가리지 않음 — v8 하단 스크림 겹침 해소). `03 AI 사각지대 진단` 14초(편향 지수 24칸 표 + 분모 5편 각주 → 시간 왜곡 → 표심 격차) · 드로어 `GenRank 원문 ↗`·`검색 열기 ↗` · 모바일 48px 접힘/펼침 · 마무리 카드(매주 자동 갱신). ffprobe 스펙 일치 · 12프레임 컨택트 시트 `docs/demo/_demo_v10_contact.jpg` · 초당 평균 휘도 최저 11.6(검은 화면 0). Google Drive 비공개 미리보기 https://drive.google.com/file/d/1HbfBQ66j2BuivjY8X_xe0GYpQd9ksmNA/view (폴더 `GenRank_v10_시연영상_20261231`). **YouTube 전체 공개 업로드는 사용자 승인 후 별도 진행** — 공개 전까지 제출란 영상 URL은 기존 `https://youtu.be/U5lJH3uP2yw`(v8) 또는 새 영상 공개 후 그 주소로 교체.
> - **제출 문안** — `docs/demo/_form_desc.txt`(2,000자 이하) · `docs/demo/_form_tools.txt`(500자 이하) v10 기준 갱신. **`genrank.com/ko-kr/contest` 제출 버튼은 누르지 않았다**(오늘 재심사 1회 소진 → 내일 2027-01-01 00:00 KST 이후 재제출).
> - **불변 확인** — `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경**(`data/`·`.github/` 61개 파일 md5 동일 · `git show --stat e338795` = README 1 + 신규 PNG 7뿐). 사이트 코드 변경 0.

> 🆕 **v9 — 심사 피드백 5축 정면돌파 (2026-12-31 · 커밋 `86b7ea6`, 라이브 https://layr8x.github.io/genrank-ott/ HTTP 200 · Deploy GitHub Pages success)**
> - **독창성·데이터의 새 쓰임 → `03 AI 사각지대 진단` 신설.** GenRank.com 2026-53주 + TMDB 국내 OTT(2026-12-31 확인)만으로 직접 계산한 새 사실. 탭 3개: `OTT 편향 지수` · `시간 왜곡` · `표심 격차`.
>   · **OTT 편향 지수** — AI 6곳 × OTT 4곳(넷플릭스·티빙·웨이브·왓챠) 언급 가중 비중 **24칸**(칸마다 N/분모/% + 막대). 분모 = K-드라마 상위 10편 중 국내 OTT 확인 5편(갯마을 차차차·오징어 게임·나의 아저씨·더 글로리·비밀의 숲)에 대한 그 AI의 언급 수 합계. ChatGPT 티빙 15/20(75%) · 네이버 AI 브리핑 21/28(75%) · Claude 12/25(48%) · Gemini 22/39(56.4%) · 구글 AI 개요 18/29(62.1%) · 네이버 AI탭 3/12(25%). 웨이브는 Gemini 10/39(25.6%) vs 네이버 AI탭 0/12(0%). 넷플릭스는 6곳 모두 100%(5편 모두 넷플릭스), 쿠팡플레이·디즈니+·라프텔은 6곳 모두 0%.
>   · **44편 OTT 공급 편중** — 넷플릭스 25/44(56.8%) · 티빙 17/44(38.6%) · 왓챠 17/44(38.6%) · 웨이브 9/44(20.5%) · 쿠팡플레이 1/44(2.3%) · 디즈니+ 0 · 라프텔 0. 한 곳에서만 볼 수 있는 작품 **17편**(OTT 있는 36편의 47.2%), 그중 **13편(76.5%)이 넷플릭스 독점**. 국내 OTT도 유튜브도 없는 작품 3편(The Wire · 플래닛 어스 2 · KBS 〈인사이트 아시아 - 차마고도〉).
>   · **시간 왜곡** — 연도 확인 42편(2편 연도 미상: 유 퀴즈 온 더 블록 · 넷플릭스): 1999년 이전 3(7.1%) · 2000~2009 10(23.8%) · 2010~2019 13(31.0%) · 2020년 이후 16(38.1%). 44편 평균 **12.0년**, 1위 9편 평균 **12.4년**. 가장 오래된 분야 **코미디 시리즈 27.6년**(평균 1998.4년작) ↔ 가장 최근 **리얼리티 TV 5.6년**(2020.4년작).
>   · **표심 격차** — 6곳 만장일치 **7/10편**, 가장 갈린 **「비밀의 숲」 Gemini 10회 vs 네이버 AI탭 0회**, 최다 단일 **Gemini→「시그널」 11회**(답변 32개 중 11개·34.4%, Gemini 언급 65회의 16.9%), 네이버 AI탭 0회 3편(갯마을 차차차·비밀의 숲·사내맞선), 최대 편중 **네이버 AI탭→「오징어 게임」 29.2%**(전체 평균 12.5%의 2.3배), 이번 주 최대 급상승 **「슈츠」 204위→2위(+202계단)**.
>   · 홈 스트립 `AI 사각지대 발견` 3장(시간 왜곡 · AI 6곳 편향 · 이번 주 급상승)이 각각 `근거 원문 · GenRank … ↗` 링크를 단다.
> - **GenRank.com 연결 전면 배치.** 분야 9곳(`/ko-kr/c/{key}`) · 질문 Q1~Q8(`/ko-kr/q/{slug}`, 질문 보드 + /q/ 8쪽 + 질문 목록) · 작품 44편(드로어 · /w/ 44쪽 · /c/ 9쪽 각 5행 · /ott/ 7쪽 · 전체 44편·검색 결과 행) · 인사이트 카드·탭의 `근거 원문`. 실제 Chromium 으로 고유 URL **86개 전부 HTTP 200**(broken 0 · 대조군 없는 slug 404) — `docs/screenshots/genrank-link-audit.json`.
> - **사용자와 문제 — 구체적인 순간.** 첫 줄 `OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요.` + 상황 스위치 `결제 직전 30초 · 구독 해지 전 · 금요일 밤`(누르면 첫 줄이 바뀜). `#data` Q&A 에 「누가, 언제 쓰나요?」 추가(총 7장).
> - **안정성.** React ErrorBoundary(`문제가 생겼어요 · 새로고침`) · 검색/필터/찜/안 본 것 0건 Empty State + 1탭 `필터 초기화` 복원 · 전체 44편 0건 카드 · 런타임 fetch(`assets/freshness.json`, AbortController 3.5초)로 `응답이 느려요…` / 오류 배너 + `다시 시도` / 실패해도 내장 데이터로 계속 · 데이터 신선도 표시(2026-53주 · 2026-12-31 확인)와 10일 초과 경고.
> - **검증.** 자동 감사 **359/359 통과**(스크린샷 68장) · `python3 scripts/verify_insights.py` **57 checks · discrepancies 0** · `python3 scripts/verify_genrank_links.py` **86/86 HTTP 200 · broken 0** · `data/*.json`·`.github/workflows/weekly_refresh.yml` **0줄 변경** · 320/360/390/768/1024/1440 가로 넘침 0px · JS 오류 0.
> - **라이브 캡처.** `docs/screenshots/v9-live-desktop.png` · `v9-live-discover.png` · `v9-live-bias-report.png` · `v9-live-time-distortion.png` · `v9-live-gap-report.png` · `v9-live-drawer-genrank.png` · `v9-live-empty-state.png` · `v9-live-freshness.png` · `v9-live-mobile.png` · `v9-live-mobile-insights.png` (사본 `docs/demo/v9-live-*.png`).
> - **시연 영상:** 기존 60.8초 v8 영상(https://youtu.be/U5lJH3uP2yw)은 핵심 흐름(OTT 선택→8/9→카드→드로어→대안→히트맵)은 그대로 맞지만, 첫 줄 문구가 v8 그대로이고 `03 AI 사각지대 진단` 이 영상에 없다 → **v9 재녹화 권장(선택)**, 제출 자체에는 영향 없음.
>
> ⬇️ (아래는 v8 당시 기록 — 이력으로 남겨 둔다)


> ✅ **v8 실측 연결·빌드 상태 (2026-12-31 · 커밋 `4dd5d9e`)**
> 1. **GenRank API v2 연결 완료.** `data/snapshots/2026-12-27.json` (엔드포인트 27개 · `meta.genrank_source = "api-snapshot"`, `confirmed_at 2026-12-31T00:19:06+09:00`). 질문별 상위 3개·브랜드 수(57·58·51·36·81·55·68·49)와 K-드라마 상위 10편 × 6곳 언급 수를 GenRank.com 공개 페이지와 대조해 일치를 확인했다. 주간 갱신은 `scripts/fetch_genrank.py` → `build_dataset.py` → `build_site.py` 순으로 자동화되어 있다.
> 2. **TMDB 실측 연결 완료 (OTT 제공 정보 + 포스터·배경 이미지).** `data/availability.json` (`verified_at 2026-12-31`, `attribution = This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.`). 44편 중 42편이 TMDB와 매칭돼 **OTT 제공 정보 + 포스터(w500) + 배경(w1280)** 을 모두 확보했다(`posters` 블록 · `poster_fetched_at 2026-12-31T00:21:33+09:00`). 1위 9편은 9편 모두 포스터가 있다. TMDB에서 못 찾은 **2편(「유 퀴즈 온 더 블록」·「넷플릭스」)** 은 타이포그래피 포스터 프레임(`어디서 볼지 아직 확인 중`)으로 두고 "없다"고 세지 않는다. 「핑계고」·「살롱드립」·「짠한형 신동엽」은 TMDB 제공처 대신 **YouTube 무료 공개**로 따로 표시한다. TMDB/JustWatch 국내 제공처 목록에는 **라프텔·유튜브**가 없어 라프텔은 0편이다(사이트 데이터 고지에 명시).
> 3. **v8 서비스명 전면 교체 + 유저 가치 4종.** 서비스 이름을 **`AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?`**(상단 바 `내 OTT에 있나?`)로 바꿨다(이전 이름 《1위인데, 못 봅니다》). ① `봤어요`/`찜` 1탭 로컬 체크(`localStorage` `gr-ott:watched` · `gr-ott:wishlist`) ② `못 봄` 작품의 「내 OTT에서 대신 볼 작품」 추천 ③ `최근작(2020~)` 필터 + `오늘 뭐 보지?` 1편 뽑기 ④ `검색 열기 ↗` 정직 표기. 여기에 v7.2의 **복수 OTT 선택 + `?ott=netflix,tving` 조합 URL · `localStorage` `gr-ott:otts` 기억 · `링크 복사`**, v7.2.1의 **모바일 48px 접힘 필터 바**가 있다. 결과를 이미지 파일로 저장하는 기능은 두지 않았고(v7.1에서 제거), 화면 안에서 `검색 열기 ↗`와 `봤어요`·`찜`으로 끝난다.
> 4. **디자인 — 다크 시네마 3단 표면 + 3×3 포스터 카드.** 캔버스 `#06070A` < 섹션·컨트롤 `#101218` < 카드·버튼 `#181B24`(호버 `#212531`), 홈 1위 9편은 **3×3 16:10 포스터 카드 그리드**(데스크톱 3열 · 모바일 2열), 상태는 그림으로 먼저 말한다(볼 수 있음 풀컬러+초록 점 · 유튜브 무료 빨간 `무료` 배지 · 못 봄 흑백 `opacity .28` + `못 봄` 배지). Astryx(`@astryxdesign/core@0.7.36` · `@astryxdesign/theme-gothic@0.7.36`, 테마 `genrank-cinema`) 컴포넌트 19종을 실제 마운트해 쓴다.
> 5. **저장소·GitHub Pages 배포·검증 완료.** https://layr8x.github.io/genrank-ott/ (HTTP 200) · 최신 커밋 **`4dd5d9e`** (https://github.com/layr8x/genrank-ott/commit/4dd5d9e) · 자동 감사 **320/320 통과** · JS 오류 0 · 1440/1280/390/360/320 가로 넘침 0px. 라이브 캡처: `docs/screenshots/v8-live-desktop.png` · `v8-live-mobile-collapsed.png` · `v8-live-drawer-alt.png` · `v8-live-recent-watched.png` · `v8-live-drawer-watched.png`.
> 6. **시연 영상 (v8 실제 라이브 화면 녹화, 1920×1080 · 30fps · 60.8초 · H.264 MP4).** `docs/demo/genrank_v8_demo_1080p.mp4` (로컬, git 미포함) · 미리보기용 Google Drive 사본 https://drive.google.com/file/d/1j6BGEajwx32_uzCThtrr4ihJ6PTBfXpi/view (비공개) · 컨택트 시트 `docs/demo/_demo_contact.jpg`. · **YouTube 전체 공개 업로드 완료 (2026-12-31): https://youtu.be/U5lJH3uP2yw** (`layr8x` 채널 · 제목 `AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나? (60초 시연) | GenRank 2027` · 전체 공개 · 아동용 아님 · AI 사용 안 함 · oEmbed HTTP 200 확인 · 공개 증빙 `docs/demo/_youtube_published.png`). 공모전 제출은 사용자 승인 뒤에 한다.

---

## 1. 작품 이름

| 입력란 | 값 |
|---|---|
| **작품 이름** | `AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?` |
| (짧은 이름 — 상단 바 워드마크) | `내 OTT에 있나?` |

- 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》는 서비스가 하는 일을 그대로 이름으로 삼았다 — AI 6곳이 1위로 뽑은 9편이 **내가 가진 OTT에 있는지** 가려 주고, `봤어요`·`찜`, 못 봄 대안 추천, `최근작(2020~)`·`오늘 뭐 보지?`까지 이어지는 서비스다. 상단 바에는 짧은 이름 `내 OTT에 있나?`를 쓴다. **v8에서 이전 이름 《1위인데, 못 봅니다》에서 개명**했다. TMDB/JustWatch 국내 실측(2026-12-31)에서 1위 9편 중 OTT 시청 가능 8편, YouTube 무료 공개 1편, 볼 수 없음 0편이다.

---

## 2. 한 줄 요약

**기본 (한 문장)**
> GenRank.com 한국어 지수에서 AI 6곳이 1위로 뽑은 드라마·애니·예능 9편을, 내가 가진 OTT(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔)에서 지금 볼 수 있는지 가려 주고, 볼 수 있으면 각 OTT의 공식 검색 화면(`검색 열기 ↗`)으로, 못 보면 내 OTT에서 대신 볼 작품을 추천하는 서비스.

**짧은 버전 (30자 안팎)**
> AI 6곳이 1위로 뽑은 9편, 내 OTT에서 지금 볼 수 있나?

---

## 3. 상세 설명 (그대로 붙여넣기)

금요일 밤 10시, 소파에서 OTT 앱을 켜기 직전. AI에게 "뭐 보지" 하고 물어본 1위 작품이 내가 가진 OTT에 없는 경우가 있다. 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》는 첫 화면에서 내 OTT를 한 번 누르면 AI 6곳이 1위로 뽑은 9편이 **지금 내 OTT에서 볼 수 있는지, 없는지**를 바로 가려 주고, 볼 수 있으면 그 OTT의 공식 검색 화면(`검색 열기 ↗`)으로 잇고, 없으면 **내 OTT에서 대신 볼 작품**을 추천한다.

**첫 화면.** 딥 시네마 옵시디언(`#06070A`) 캔버스 위에 3단 표면(`#06070A` < `#101218` < `#181B24`)으로 층을 나눴고, 실제 TMDB 포스터가 주인공이다. 56px 유리 내비 — 왼쪽에 새 브랜드 심볼(열린 뷰파인더 + 한 점)과 워드마크 `내 OTT에 있나?`, 가운데 `1위 9편 · 전체 44편 · AI 비교 · 출처`, 오른쪽 `GenRank.com ↗`. 그 아래 아이브로우(`2026 53주차 · 12.27`), 헤드라인 `AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?`, 한 줄 부제 `내 OTT를 고르면 못 보는 작품이 바로 보여요.`. 오른쪽에 **판정 점수** — 거대한 `8 / 9`, 그 아래 **9칸 세그먼트 게이지**(볼 수 있음 초록 · 유튜브 무료 빨강 · 못 봄 어두운 칸, `role="img"` 요약 문장 포함), 한 줄 판정 `볼 수 있음 8 · 무료 1 · 못 봄 0`, 다음 힌트 `구독 하나면 빈칸이 생겨요 (디즈니+ 0/9)`, 보조 배지 `평균 12.4년 된 작품`, 그리고 `?` 팝오버(편수 세는 방법). 그 아래 **OTT 필터 독** — `전체 · 넷플릭스 · 티빙 · 쿠팡플레이 · 웨이브 · 디즈니+ · 왓챠 · 라프텔 · 구독 없음` 9개 칩(각 칩에 공식 OTT 로고 + 6px 브랜드 컬러 도트, 데스크톱 한 줄 40px). 왼쪽 안내는 선택 전 `내 OTT 선택`, 고르면 `넷플릭스 선택 중`(여러 곳이면 `넷플릭스 + 티빙 선택 중`) + `링크 복사`. 이어서 **빠른 필터 바** `전체 (9) · 볼 수 있음 (8) · 무료 (1) · 못 봄 (0) · 안 본 것 (9) · 찜 (0)` + 독립 토글 `최근작(2020~)` + 검색창(`제목 또는 장르 검색…`, `/` 키캡). 카드 헤더 왼쪽 `이번 주 1위 9편`, 오른쪽 `오늘 뭐 보지?` 버튼. 바로 아래 **3×3 포스터 카드 그리드(9편, 16:10 크롭)** 가 들어온다. 카드는 좌상단 `01`–`09` 순위 배지 + 하단 스크림 위 제목·분야·연도·어디서 보는지(초록 점) + `검색 열기 ↗` 소프트 버튼 — 상태가 그림으로 먼저 말한다: 볼 수 있음은 풀컬러, 유튜브 무료는 풀컬러 + 빨간 `무료` 배지, **못 봄은 흑백 `opacity .28`로 꺼진 포스터 + 흰 `못 봄` 배지**. 칩을 누르면 점수·판정·게이지·카드·빠른 필터·전체 44편 카운트가 즉시 바뀐다(넷플릭스 → `7 / 9` · `넷플릭스로 7편 · 무료 1 · 못 봄 1` · `티빙을 더하면 1편을 더 볼 수 있어요` → 「강철의 연금술사: BROTHERHOOD」가 흑백으로 가라앉으며 `못 봄`, 캡션에 `티빙·쿠팡플레이·왓챠에 있음`). 카드에 마우스를 올리면 살짝 떠오르고 포스터가 확대된다. 선택은 `localStorage`와 주소(`?ott=netflix,tving`)에 함께 저장된다.

**화면에서 되는 것**

- **내 OTT 판정 · 복수 OTT 선택**: 기본(OTT 미선택)은 **8 / 9 편 볼 수 있어요 · 볼 수 있음 8 · 무료 1 · 못 봄 0**. 넷플릭스만 고르면 **7 / 9 · 넷플릭스로 7편 · 무료 1 · 못 봄 1 · 티빙을 더하면 1편을 더 볼 수 있어요** — 못 보는 1편은 「강철의 연금술사: BROTHERHOOD」(티빙·쿠팡플레이·왓챠에 있음). 디즈니+만 고르면 **0 / 9 · 디즈니+로 0편 · 무료 1 · 못 봄 8 · 넷플릭스를 더하면 7편을 더 볼 수 있어요**, 구독 없음은 **1 / 9**(유튜브 무료 「핑계고」). 여러 곳을 함께 고를 수 있다 — 넷플릭스+티빙 → `볼 수 있음 8 · 무료 1 · 못 봄 0`, 넷플릭스+디즈니+ → `7편 · 무료 1 · 못 봄 1`. `전체`를 누르면 선택 해제, 마지막 칩을 끄면 자동으로 `전체`로 돌아온다.
- **조합 URL · 기기 기억 · 링크 복사**: 선택 조합이 주소에 그대로 남는다 — `?ott=netflix,tving` · `?ott=disneyplus` · `?ott=none`(구독 없음). 쿼리가 저장값보다 우선하고, 같은 기기에서 다시 오면 `localStorage`(`gr-ott:otts`)로 복원된다. 선택 중이면 `링크 복사` 버튼이 나타나 1.5초 `복사했어요`로 바뀐다.
- **`봤어요` / `찜` 1탭 체크**: 드로어(바텀시트) 판정 줄 아래 컴팩트 2버튼 — `봤어요`(아이보리) · `찜`(앰버). 로그인 없이 이 기기에만 저장한다(`localStorage` `gr-ott:watched` · `gr-ott:wishlist`). 홈 카드 우상단에 절제된 `✓ 봤음` 체크 + 은은한 감쇠(`opacity .78`, 흑백 아님) / 앰버 `찜` 마크가 붙고, 빠른 필터의 `안 본 것 (9)` · `찜 (0)` 개수가 실시간으로 연동된다(봤어요 1편 → `안 본 것 (8)` · `찜 (1)`). `전체 44편` 각 행에도 `봤음`·`찜` 플래그와 데스크톱 원탭 토글(`봤어요`·`찜`)이 있고, 새로고침해도 복원된다.
- **못 봄 대안 추천**: 현재 OTT 조합에서 작품이 `못 봄`이면 드로어(바텀시트)에 「내 OTT에서 대신 볼 작품」 1~2편이 뜬다(실제 포스터 썸네일 · 제목 · 제공 OTT · `보기 →`, 누르면 같은 드로어가 그 작품으로 전환). 같은 분야 우선, 없으면 전체 44편 상위작에서 정직하게 대체하고 `같은 분야에 없어 전체 상위작에서 골랐어요` 1줄을 붙인다. 검증: 디즈니+ → 「갯마을 차차차」(못 봄) → **「핑계고」·「살롱드립」** · 넷플릭스 → 「강철의 연금술사: BROTHERHOOD」(못 봄) → 같은 분야 애니 「진격의 거인」·「스파이×가족」.
- **`최근작(2020~)` + `오늘 뭐 보지?`**: `최근작(2020~)` 토글은 `year >= 2020` 실측 — 홈 1위 9편 중 3편(갯마을 차차차·나는 SOLO·핑계고), 전체 44편 중 16편. 켜면 홈 9편·전체 44편·빠른 필터 카운트가 모두 즉시 줄어든다(`전체 (3) · 볼 수 있음 (2) · 무료 (1)`). 카드 헤더 오른쪽 `오늘 뭐 보지?` 버튼(모바일 44px)을 누르면 현재 OTT 조합으로 볼 수 있거나 무료인 작품 중 `봤어요`를 뺀 1편을 뽑아 드로어(바텀시트)로 바로 연다. 뽑기로 열렸을 때만 `다시 뽑기` 버튼이 보이고, 모두 이미 봤으면 `안 본 작품을 다 보셨네요! 전체에서 뽑았어요` 토스트 뒤 볼 수 있는 전체에서 뽑는다.
- **이번 주 발견**: AI 6곳이 1위로 뽑은 9편 가운데 **1편(11%) 「핑계고」(토크쇼 1위)는 국내 OTT에는 없고 YouTube에서 무료 공개**된다. 나머지 8편은 모두 국내 OTT에서 볼 수 있다: 「갯마을 차차차」는 넷플릭스·티빙, 「언내추럴」은 넷플릭스·티빙·웨이브·왓챠, 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠, 「런닝맨」은 넷플릭스·왓챠.
- **하나만 더 고른다면?**: 지금 고른 OTT를 기준으로 안 고른 OTT마다 "+N편 열려요"(1~5위는 +M편)를 세어 순서대로 보여 준다. 줄(`추가하고 비교 →`)을 누르면 그 자리에서 더해지고 점수·카드·전체 44편 카운트·추천 목록이 다시 계산된다. 아무것도 안 골랐을 때의 후보는 넷플릭스 +7 · 왓챠 +4 · 티빙 +3 · 웨이브 +2 · 쿠팡플레이 +1 · 디즈니+ 0 · 라프텔 0편. 맨 아래 "전부 보려면 최소 2곳 — OTT에 있는 1위 8편을 모두 보려면 넷플릭스 · 티빙. 나머지 1편(「핑계고」)은 유튜브에서 무료로 볼 수 있어요." · 이 문단 끝에 `출처: GenRank.com`.
- **같은 질문을 물었는데, AI마다 1위가 달라요**: K-드라마 상위 10편 × AI 6곳의 언급 횟수(답변 32개 중 그 작품을 언급한 답변 수, 2026-12-06~2026-12-27)를 앰버/아이보리 5단계 히트맵으로(0회는 `—` + `0회`) — Astryx `Table`. 칸을 누르면 그 AI가 고른 작품, 작품 이름을 누르면 그 작품의 6곳 선택이 한 줄로 열린다. `순위대로` / `의견이 갈린 순` 정렬. 예: 「갯마을 차차차」는 6곳 중 5곳이 언급(네이버 AI탭 0회), 「비밀의 숲」은 Gemini 10회·네이버 AI탭 0회, 「시그널」은 Gemini 11회.
- **질문 8개, 1위는 8번 바뀌었어요**: Astryx `TabList` 탭 8개(`Q1 · 기프트` … `Q8 · 오징어 게임`)와, 누르면 열리는 상위 3편(순위 칩 · 미니 바 · 매칭 작품 썸네일 · 질문 랭킹 점수 · 답변에 나온 작품 수). 질문 8개에서 1위는 **8번 모두 달랐다** — 종합 1위 「갯마을 차차차」가 1위인 질문은 "힐링되는 드라마 추천해 줘" 하나뿐이고(로코 질문에서는 3위, 나머지 6개 질문에서는 상위 3편 밖), "역대 최고의 한국 드라마는?"은 모래시계, "글로벌하게 가장 인기 있는 K-드라마는?"은 오징어 게임, "요즘 방영 중인 드라마 중에 재밌는 거 뭐야?"는 기프트, "설레는 로코 드라마 추천해 줘"는 사내맞선이다.
- **포스터 상세**: 데스크톱은 Astryx `Drawer`(520px), 모바일(640px 미만)은 Astryx `BottomSheet`로 열린다. 포스터 · 제목 · 연도 · `Badge` 판정 · 제공 OTT · `봤어요`/`찜` · 플랫폼 이름을 그대로 쓴 검색 버튼(`넷플릭스 검색 ↗` · `티빙 검색 ↗` · `유튜브 검색 ↗`, 제공처 URL이 전부 공식 검색 화면이라 버튼에도 검색임을 밝힌다) · 못 봄일 때 대안 추천 · AI 6곳 언급 막대 6줄 · `출처: GenRank · TMDB` + `플랫폼 직통 재생 URL 대신 공식 검색 화면을 열어요.` + `작품 페이지 →`. Esc·바깥 클릭·닫기로 닫고, 열려 있는 동안 배경은 `inert`다.
- **전체 목록 · 필터**: `01 전체 목록` — 홈 9편 말고 44편 전체. 「전체 44편 보기 ↓」를 누르면 분야 세그먼트(`전체 44 · 한국드라마 · 해외시리즈 · 애니 · 예능·다큐`)와 실시간 카운트(OTT 미선택 시 `44편`, 넷플릭스 선택 시 `44편 중 25편 볼 수 있음`)가 있는 보드가 펼쳐지고, 행마다 `01..44` 번호 칩 · 44×64 썸네일 · 분야·카테고리 순위 · 상태 점 · `봤어요`·`찜` 원탭 토글 · `검색 열기 ↗`가 붙는다.
- **데이터 출처**: 차가운 스펙 표 대신 Q&A 6개("이 1위, 어디서 온 걸까요?" · "어디서 볼 수 있는지, 어떻게 알았나요?" · "유튜브에서만 보는 작품도 있나요?" · "어디서 볼지 아직 모르는 작품도 있나요?" · "언제 다시 바뀌나요?" · "AI가 뽑은 1위, 어떻게 읽으면 좋을까요?"). 방법론 v7.3 · API v2 · poster_path w500 · HTTP 200 확인 같은 **기술·출처 상세는 Astryx `Collapsible` `데이터 출처·기술 상세 보기`** 에 그대로 남겨 두었다(상세 안에 Q4 각주: 원본 데이터에 「넷플릭스」(다큐멘터리 시리즈 4위)가 엔티티로 잡힌 이유).
- **정적 HTML 71쪽**: 홈 1 · 카테고리 9 · 작품 44 · OTT 7 · 질문 9 = 70쪽 + 404 1쪽. 페이지마다 그 내용에 맞는 제목·설명·OG 그림(1200×630 PNG 70장)·canonical·JSON-LD 가 있고, 모든 내용이 첫 HTML에 들어 있다(정적 생성, JS 없이도 1위 9편이 보인다). `robots.txt` 는 전체 허용, `sitemap.xml` 70개 주소.
- **매주 월요일 06:00 KST 자동 갱신**: GenRank.com 한국어 지수는 일요일 00:00 KST에 새 주가 시작된다. 일요일에는 API 한도가 낮아(분 10·일 100) 피하고, 월요일 아침에 새 주를 읽어 스냅샷을 교체하고 다시 배포한다(GitHub Actions `weekly_refresh.yml`, cron `0 21 * * 0` UTC = 월 06:00 KST). 저장소에는 키를 커밋하지 않고 Actions Secrets만 쓴다. 브라우저에서는 GenRank.com·TMDB를 호출하지 않는다(키 노출 0).
- **모바일 (390×844)**: 767px 이하는 필터가 **48px 1줄 컴팩트 바**(`내 OTT · 전체 ▾` + 🔍 44×44)로 접혀 첫 화면에 포스터 카드 6장이 바로 보인다. 바를 탭하면 OTT 3×3 칩 + 빠른 필터 2열×3행(44px) + `최근작(2020~)` 전폭 토글 + `초기화`·`완료` 패널이 펼쳐지고, 고르면 요약이 `넷플릭스` · `넷플릭스 + 티빙` · `넷플릭스 · 못 봄`처럼 바뀐다. 320/360/390 가로 넘침 0px.
- **출처 표기**: 모든 페이지 푸터, 드로어, 작품 페이지, OG 70장에 **`출처: GenRank.com`** 과 **`This product uses the TMDB API but is not endorsed or certified by TMDB.`** 를 눈에 보이는 글자로 적는다(전 71쪽 HTML 자동 확인). 모든 수치 옆에 측정 주(2026-53주)와 그 수치가 나온 GenRank.com 페이지 링크를 단다. OTT 제공 정보 출처는 `Watch provider data provided by JustWatch.` 로 함께 밝힌다.

**브랜드.** **열린 뷰파인더 + 한 점** — 둥근 프레임의 오른쪽 위 모서리가 열려 있고(볼 수 없는 1위), 안에는 초점 한 점만 남는 극도로 절제된 기하 심볼이다. 16px 파비콘 · 26px 헤더 · 180/512px 앱 아이콘 · OG 70장 · 푸터가 같은 기하를 쓰고, 워드마크는 `내 OTT에 있나?`(700) 한 무게. 푸터에는 전체 이름 `AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?`를 적는다. 검수 시트 `docs/brand/brand-audit-sheet.png`.

**디자인.** **MUBI · Letterboxd식 다크 시네마**다 — 컬러는 포스터가 담당하고 UI는 무채색(아이보리/화이트 + 앰버 액센트)만 쓴다. 3단 표면 `#06070A`(캔버스) < `#101218`(섹션·컨트롤) < `#181B24`(카드·버튼, 호버 `#212531`) · 헤어라인 `rgba(255,255,255,.08)` · 글자 `#F5F5F4` / `#A3A9B1` / muted(본문 WCAG AA 4.5:1 이상) · 볼 수 있음 초록 도트 `#4ADE80`, 빨간 강조는 유튜브 무료 하나뿐. 모든 섹션이 하나의 컨테이너(`--wrap: 1180px`) 안에서 좌우 엣지 0px 오차로 정렬된다. 디자인 시스템은 **Astryx**(`@astryxdesign/core@0.7.36` · `@astryxdesign/theme-gothic@0.7.36`)를 실제로 쓴다. 홈의 상호작용은 React 19 + Vite 번들(`assets/bundle/genrank.js`)로 마운트되고, `astryx theme build` 로 만든 자체 다크 테마 **`genrank-cinema`** 위에서 **19종 컴포넌트**가 실행된다: `Theme` · `ToggleButtonGroup`/`ToggleButton`(OTT 필터 독 · `최근작(2020~)` · 드로어 `봤어요`/`찜`) · `SegmentedControl`(빠른 필터 · 분야 · 표심 정렬) · `TextInput`(제목 검색) · `Button` · `Badge`(드로어 판정) · `Drawer`(데스크톱 상세) · `BottomSheet`(모바일 상세) · `Toast` · `StatusDot` · `ProgressBar`(하나 더 고르면) · `Tooltip` · `HoverCard`(무료 작품 안내) · `Popover`(편수 세는 방법) · `Table`(AI 6곳 표심) · `TabList`/`Tab`(질문 8개) · `Collapsible`(데이터 출처·기술 상세). 모양만 흉내 낸 CSS 가짜 컴포넌트는 0건이다. 서체는 전 페이지·OG 70장 전부 Pretendard 한 서체(가변 woff2 1벌, 외부 CDN 없음), 숫자만 `tabular-nums`. **UX 라이팅**은 전 화면 해요체 생활 언어다: 부제 `내 OTT를 고르면 못 보는 작품이 바로 보여요.`, 상태 이름(`볼 수 있어요` / `유튜브에서 무료` / `볼 수 없어요` / `내 OTT엔 없어요` / `어디서 볼지 아직 확인 중`), 버튼(`검색 열기 ↗` · `추가하고 비교` · `오늘 뭐 보지?` · `다시 뽑기` · `봤어요` · `찜` · `링크 복사` · `작품 페이지 →`), 빈 상태·토스트까지 다듬었다. 404 페이지는 "찾으시는 화면이 없어요"와 이번 주 1위 목록·OTT별 링크. 결과를 이미지 파일로 저장하는 기능은 두지 않았다(v7.1에서 제거) — 대신 카드·드로어·44편 행의 `검색 열기 ↗`와 `봤어요`·`찜`으로 서비스의 목적을 화면 안에서 끝낸다. 키보드 포커스 링은 2px 화이트/offset 3px, `prefers-reduced-motion` 에서는 모든 전환을 멈춘다.

**정직하게 밝히는 것.** OTT 제공 정보(어디서 보나)는 **TMDB API(JustWatch) 국내(KR) 제공처 실측**(확인일 **2026-12-31**)이고, 포스터·배경 이미지는 **TMDB API v3** (`/tv/{id}` `poster_path` w500 · `backdrop_path` w1280, 이미지 URL HTTP 200 확인, 44편 중 42편, `poster_fetched_at 2026-12-31T00:21:33+09:00`)에서 받았다. GenRank.com 순위·질문·6곳 언급 수는 **GenRank API v2** 2026-53주 스냅샷(**2026-12-31** 확인, `data/snapshots/2026-12-27.json`)에서 받았다. AI가 추천한 "1위"는 품질·판매 순위가 아니라 6곳이 같은 질문에 그 작품을 가장 자주·앞서 언급했다는 뜻이다. **제공처 링크는 작품 직통 재생 URL이 아니라 각 OTT의 공식 검색 화면**이라 버튼도 `검색 열기 ↗`로 정직하게 적는다. **한계 셋**: ① TMDB/JustWatch 국내 제공처 목록에 라프텔과 유튜브가 없어 라프텔은 0편으로 표시되고, 유튜브 무료 공개 3편(「핑계고」·「살롱드립」·「짠한형 신동엽」)은 "YouTube 무료 공개"로 따로 적는다. ② TMDB에서 작품을 찾지 못한 2편(「유 퀴즈 온 더 블록」·「넷플릭스」)은 타이포그래피 포스터 프레임과 `어디서 볼지 아직 확인 중`으로 표시하고 없음으로 세지 않는다 — 1위 9편은 9편 모두 포스터와 제공 정보가 확인됐다. ③ 제공 정보는 확인일 기준이며 바뀔 수 있다(사이트에 확인일 표기). 제휴·광고는 없다.

**API 연결 문장(적용 완료)** — 위 문단에 반영했다: GenRank.com **API v2**(한국어 지수)에서 2026-53주 스냅샷을 받아 빌드했습니다. 매주 월요일 06:00 KST에 `/runs` 로 새 주가 완료됐는지 확인하고 `/categories/{key}/rankings`, `/questions/{slug}/results`, `/categories/{key}/matrix` 를 다시 읽어 갱신합니다.

---

## 4. 직접 써 보며 발견한 사실 3가지

**① 9편 중 1편은 국내 OTT에는 없고 YouTube에서만 무료다. 넷플릭스 하나로는 7편뿐이다.**
AI 6곳이 1위로 뽑은 9편 가운데 「핑계고」(토크쇼 1위)는 TMDB/JustWatch 국내 제공처 어디에도 없고, 공식 YouTube 채널에서만 무료로 공개된다 — 화면에는 `YouTube 무료 공개`로 적는다. 넷플릭스로 볼 수 있는 건 갯마을 차차차·Breaking Bad·프렌즈·언내추럴·나는 SOLO·Our Planet·런닝맨 7편 — 「갯마을 차차차」는 넷플릭스·티빙, 「언내추럴」은 넷플릭스·티빙·웨이브·왓챠, 「나는 SOLO」는 넷플릭스·웨이브·왓챠, 「런닝맨」은 넷플릭스·왓챠에서 본다. 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠에만 있어 넷플릭스만으로는 못 본다. 한 곳에서만 볼 수 있는 1위가 3편(Breaking Bad·프렌즈·Our Planet, 모두 넷플릭스)이라, OTT에 있는 1위 8편을 다 보려면 최소 2곳(넷플릭스+티빙, 또는 넷플릭스+쿠팡플레이/왓챠)이 필요하다. 디즈니+와 라프텔을 쓰면 이번 주 1위는 0편이다(라프텔은 TMDB 국내 제공처 목록에 없음).

**② "K-드라마 1위"는 질문 8개에서 8번 다 바뀐다.**
종합 1위 「갯마을 차차차」가 1위로 꼽힌 질문은 "힐링되는 드라마 추천해 줘" 하나뿐이다. "역대 최고의 한국 드라마는?"은 모래시계, "글로벌하게 가장 인기 있는 K-드라마는?"은 오징어 게임, "요즘 방영 중인 드라마 중에 재밌는 거 뭐야?"는 기프트, "설레는 로코 드라마 추천해 줘"는 사내맞선, "재밌는 사극 드라마 추천해 줘"는 옷소매 붉은 끝동, "밤새 정주행할 한국 드라마 추천해 줘"는 더 글로리, "몰입감 있는 한국 스릴러 드라마 추천해 줘"는 괴물 (2021년 드라마). 갯마을 차차차는 "설레는 로코 드라마 추천해 줘"에선 3위고, 나머지 6개 질문에선 상위 3개에도 없다. 이번 주 K-드라마 1위도 지난주 오징어 게임에서 갯마을 차차차로 바뀌었다.

**③ "AI 6곳이 1위"는 6곳이 같은 답을 냈다는 뜻이 아니다.**
갯마을 차차차는 6곳 중 5곳이 언급했지만 네이버 AI탭은 한 번도 부르지 않았다(0회). 「비밀의 숲」은 Gemini가 10회 부르는 동안 네이버 AI탭은 0회다. 「시그널」은 Gemini가 11회로 가장 많이 불렀다. Gemini는 K-드라마 상위 10개에서 합쳐 65회, 10편 모두에서 언급됐다. (답변 32개 중 언급한 답변 수 · 2026-12-06~2026-12-27 · 출처: GenRank.com)

---

## 5. 사용한 AI 도구 및 범위 (투명 표기)

| 도구·데이터 | 쓴 범위 |
|---|---|
| **Claude Code (Anthropic)** — AI 코딩 도구 | 코드 작성, 테스트 스크립트, 문구 초안 보조. 아이디어·무엇을 만들지·화면 구성과 기능 결정·디자인 방향·데이터 해석·최종 검수는 사람. |
| **GenRank.com 한국어 지수 2026-53주 — API v2 스냅샷** | 카테고리 9개 1~5위(지난주 순위 포함), K-드라마 질문 8개와 질문별 상위 3개·브랜드 수, K-드라마 상위 10개 × 6곳 언급 수. 2026-12-31 API v2로 수집(엔드포인트 27개, `data/snapshots/2026-12-27.json`). 질문별 상위 3개·브랜드 수·언급 수는 공개 페이지와 대조 일치. |
| **TMDB API / JustWatch** | 국내(KR) OTT 제공 정보(구독 포함·무료·광고 포함 무료만, 대여·구매 제외)와 포스터(w500)·배경(w1280) 이미지. 2026-12-31 실측(`data/availability.json`·`posters`). 44편 중 42편 확인(포스터·백드롭 포함), 2편(「유 퀴즈 온 더 블록」·「넷플릭스」)은 TMDB 미등록이라 타이포그래피 프레임 처리. 「핑계고」·「살롱드립」·「짠한형 신동엽」은 YouTube 무료 공개로 별도 표시. 라프텔·유튜브는 TMDB KR 제공처 목록에 없음. *This product uses the TMDB API but is not endorsed or certified by TMDB.* / *Watch provider data provided by JustWatch.* |
| **글꼴** | Pretendard 한 서체(© 2021 Kil Hyung-jin, OFL 1.1) — 제목·본문·숫자 전부. 사이트 글자만 서브셋해 가변 woff2 한 벌로 동봉(외부 CDN 없음). |
| **이미지·음악·영상** | 포스터·배경 이미지만 TMDB 제공 이미지(`image.tmdb.org/t/p/w500`·`w1280`)를 쓰고, 나머지(브랜드 심볼·OTT 공식 벡터 마크·포스터 없는 작품의 타이포그래피 프레임·OG 이미지)는 CSS·SVG·Pillow로 코드로 그렸다. AI 생성 이미지·음성·영상 없음. 시연 영상은 실제 라이브 사이트 화면을 자동 브라우저(Playwright)로 조작·녹화했고, 자막·커서 표시만 오버레이로 얹었다. UI 는 Astryx(`@astryxdesign/core@0.7.36` · `@astryxdesign/theme-gothic@0.7.36`)를 React 19 아일랜드로 실제 마운트해 쓴다(컴포넌트 19종 · 테마 `genrank-cinema`). |

---

## 6. 데이터 출처·수집 방법·라이선스

- **출처**: GenRank.com 한국어 지수 2026-53주 (에디션 2026-12-27, 방법론 v7.3) · https://www.genrank.com/ko-kr
- **수집 방법**: GenRank API v2(모든 라우트 GET, `language=ko`)로 2026-12-31 수집해 `data/snapshots/2026-12-27.json` 스냅샷으로 저장했다: `/runs`, `/models`, `/categories/{key}/rankings`, `/categories/{key}/questions`, `/questions/{slug}/results`, `/categories/{key}/matrix` (엔드포인트 27개 경로). 상시 크롤링이 아니다. 주 1회(월요일 06:00 KST) GitHub Actions가 같은 경로로 다시 읽어 갱신한다. 질문별 상위 3개·브랜드 수·6곳 언급 수는 공개 페이지 값과 대조해 일치를 확인했다. 자세한 표는 README.
- **출처 표시**: GenRank.com 이용약관 §3의 출처 표시 조건에 따라 화면 곳곳에 `출처: GenRank.com` 을 적는다(전 71쪽 HTML 푸터·드로어·작품 페이지·OG 70장). 지수 전체를 다시 배포하지 않고, 카테고리 1~5위·질문별 상위 3개·K-드라마 상위 10개 표심만 보여 준다.
- **OTT 제공 정보**: TMDB API(JustWatch) — 2026-12-31 국내(KR) 실측. *This product uses the TMDB API but is not endorsed or certified by TMDB.* / *Watch provider data provided by JustWatch.*
- **포스터·배경 이미지**: TMDB API — `poster_path` w500 · `backdrop_path` w1280 · 이미지 URL HTTP 200 확인 · 2026-12-31 수집 · 44편 중 42편(포스터 없는 2편은 타이포그래피 프레임). *This product uses the TMDB API but is not endorsed or certified by TMDB.*
- **OTT 링크**: 각 OTT의 **공식 검색 화면**으로 넘겨 해당 작품을 찾는 방식(작품 직통 재생 URL 없음 → 버튼 표기도 `검색 열기 ↗`). 제휴·광고 아님.
- **주의 문구**: AI가 추천한 순위는 품질·판매 순위가 아니며 같은 카테고리·같은 주 안에서만 비교할 수 있다 — 푸터·드로어·`#data` 에 명시.

---

## 7. GitHub 저장소

- **저장소 이름**: `layr8x/genrank-ott` → https://github.com/layr8x/genrank-ott
- **최신 커밋**: https://github.com/layr8x/genrank-ott/commits/main — v10 README·실화면 캡처 `e338795`(사이트 코드는 v9 `2464dd7` 그대로, 이 문서 갱신은 뒤이은 docs 커밋) · 이전: `2464dd7`(v9) · `4dd5d9e`(v8)
- **About (설명, 복사해서 붙여넣기)**
  > AI 6곳이 1위로 뽑은 드라마·애니·예능 9편, 내 OTT(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔)에서 지금 볼 수 있는지 가려 주고, 검색 열기 ↗와 봤어요·찜·못 봄 대안 추천으로 잇는 정적 웹 서비스. GenRank.com 한국어 지수 2026-53주 API v2 + TMDB/JustWatch 국내 실측. 70쪽 정적 페이지 + OG 70장.
- **Website**: https://layr8x.github.io/genrank-ott/ (GitHub Pages 배포 완료 · HTTP 200 · 2026-12-31 확인)
- **Topics**: `genrank` `genrank-2027` `ott` `korea` `kdrama` `netflix` `tving` `coupangplay` `wavve` `static-site` `python` `accessibility`
- **README 첫 화면(첫 50줄, v10)**: 라이브 링크 · 여는 순간 · 실제 화면 미리보기 4장(`home-desktop.png` · `ai-blindspot.png` · `disney-alt.png` · `mobile-collapsed.png`, + `drawer-alt.png` · `ai-blindspot-time.png` · `ai-blindspot-gap.png`) · **실제 코드 기준 GenRank.com API 경로 표** · 로컬 실행 명령어 · 다시 찾아오는 이유(`localStorage` 3키 + 매주 월요일 06:00 KST 자동 갱신) · `출처: GenRank.com` — GitHub https://github.com/layr8x/genrank-ott#readme
- **시연 영상 (v10 — 최신)**: `docs/demo/genrank_v10_demo_1080p.mp4` (1920×1080 · 30fps · 59.5초 · H.264 High yuv420p · faststart · 무음 · 11,840,626 bytes · md5 `c6b81b9892f7ad3d9af83090deac5454`) · 컨택트 시트 `docs/demo/_demo_v10_contact.jpg`. git 미포함(`docs/demo/` gitignore). **Google Drive 비공개 미리보기: https://drive.google.com/file/d/1HbfBQ66j2BuivjY8X_xe0GYpQd9ksmNA/view** · **YouTube 전체 공개 업로드: 대기(사용자 승인 후 별도 진행)** — 그 전까지 제출란 영상 URL은 아래 v8 YouTube 주소를 그대로 쓴다.
- **시연 영상**: `docs/demo/genrank_v8_demo_1080p.mp4` (1920×1080 · 30fps · 60.8초 · H.264 yuv420p · faststart · 무음 · 16,738,440 bytes · md5 `9f0702a03811bb7769053b3c72f3739b`) · 컨택트 시트 `docs/demo/_demo_contact.jpg`. 대용량이라 git에는 넣지 않는다. **YouTube 전체 공개(2026-12-31): https://youtu.be/U5lJH3uP2yw** (oEmbed HTTP 200 · 제목 일치 확인) · Google Drive 미리보기 사본(비공개): https://drive.google.com/file/d/1j6BGEajwx32_uzCThtrr4ihJ6PTBfXpi/view. **제출란에는 YouTube 공개 주소 https://youtu.be/U5lJH3uP2yw 를 적는다.**

---

## 8. 소셜 게시 원고 (인기상 · 확산 20점)

> 인기상 집계는 **2027-01-15 18:00**. 소개 글과 영상에 **GenRank.com 과 API** 가 나와야 하고, 조회·스타·좋아요를 사거나 조작하면 심사에서 빠진다. 사이트 주소는 https://layr8x.github.io/genrank-ott/ · 첨부 이미지는 `docs/screenshots/v8-live-desktop.png`(홈) · `v8-live-drawer-alt.png`(못 봄 대안 추천) · `v8-live-recent-watched.png`(최근작·봤음) · `v8-live-mobile-collapsed.png`(모바일) · 시연 영상은 YouTube 공개 링크 https://youtu.be/U5lJH3uP2yw 를 붙인다.

### X (단문 · 이미지 1장 첨부: `docs/screenshots/v8-live-desktop.png`)

> AI 6곳이 1위로 뽑은 드라마·애니·예능 9편 중 1편(「핑계고」)은 국내 OTT에는 없고 YouTube에서만 무료로 공개됩니다. 「갯마을 차차차」는 넷플릭스·티빙, 「언내추럴」은 넷플릭스·티빙·웨이브·왓챠, 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠.
> 내 OTT를 고르면 9편 중 뭘 볼 수 있고 뭘 못 보는지 바로 가려 주고, 못 보면 대신 볼 작품까지 추천해 줍니다. GenRank.com API로.
> https://layr8x.github.io/genrank-ott/
> #젠랭크 #GenRank

### X (4연 스레드)

> **1/4** AI 6곳이 1위로 뽑은 9편, 넷플릭스 하나로는 7편뿐입니다. 갯마을 차차차, Breaking Bad, 프렌즈, 언내추럴, 나는 SOLO, Our Planet, 런닝맨. 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠에만, 「핑계고」는 국내 OTT에는 없고 YouTube에서 무료로 공개됩니다.
>
> **2/4** 한 곳에서만 볼 수 있는 1위는 3편 — Breaking Bad·프렌즈·Our Planet, 모두 넷플릭스입니다. 이번 주 OTT에 있는 1위 8편을 다 보려면 OTT 2곳(넷플릭스 + 티빙/쿠팡플레이/왓챠 중 하나)이면 됩니다. 나머지 1편은 OTT에 없습니다.
>
> **3/4** K-드라마는 질문 8개에서 1위가 8번 다 바뀝니다. "역대 최고"는 모래시계, "글로벌"은 오징어 게임, "힐링"이라야 갯마을 차차차. "AI 6곳 1위"는 6곳 만장일치가 아닙니다 — 갯마을 차차차는 6곳 중 5곳, 네이버 AI탭은 0회.
>
> **4/4** 내 OTT만 고르면 9편 판정, 못 보는 작품엔 "내 OTT에서 대신 볼 작품" 추천, 봤어요·찜 1탭 체크, 최근작만 골라 보기와 "오늘 뭐 보지?" 뽑기까지. GenRank.com 한국어 지수 2026-53주 API로 만들었습니다. https://layr8x.github.io/genrank-ott/ #젠랭크 #GenRank

### Threads (이미지 2장: `v8-live-desktop.png`, `v8-live-drawer-alt.png`)

> 금요일 밤 "뭐 보지" 하고 AI에게 물었는데, 1위로 뽑은 그게 내 넷플릭스에 없는 거 알았을 때.
> GenRank.com 한국어 지수 2026-53주로 확인하니 AI 6곳이 1위로 뽑은 9편 중 1편(「핑계고」)은 국내 OTT에는 없고 YouTube에서만 무료로 공개돼요. 넷플릭스 하나로는 7편, 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠에만 있습니다.
> 내 OTT를 고르면 9편을 볼 수 있는지 없는지 바로 가려 주고, 못 보면 그 OTT에서 대신 볼 작품(「핑계고」·「살롱드립」)을 추천해 줍니다. 봤어요·찜, "오늘 뭐 보지?" 뽑기도 있어요. GenRank.com API를 씁니다. (공모전 2027 개발 트랙 출품작) https://youtu.be/U5lJH3uP2yw
> https://layr8x.github.io/genrank-ott/
> 당신이 가진 OTT에는 이번 주 1위가 몇 편 있나요? #젠랭크 #GenRank

### LinkedIn

> AI 6곳이 1위로 뽑은 드라마·애니·예능 9편 가운데 1편(「핑계고」)은 국내 OTT에는 없고 YouTube에서만 무료로 공개됩니다. 넷플릭스 하나로 볼 수 있는 건 7편뿐이고, 「강철의 연금술사: BROTHERHOOD」는 티빙·쿠팡플레이·왓챠에만 있어 넷플릭스만으로는 못 봅니다.
>
> 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》는 GenRank.com 한국어 지수(2026-53주)에서 AI 6곳이 1위로 뽑은 작품을 내가 가진 OTT(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔) 기준으로 가려 주고, 볼 수 있으면 각 OTT의 공식 검색 화면(검색 열기 ↗)으로, 못 보면 내 OTT에서 대신 볼 작품으로 잇는 정적 웹 서비스입니다. GenRank.com API 공모전 2027 개발 트랙 출품작으로 만들었습니다.
>
> 화면에서 보려고 만든 것만 적으면 — ① 내 OTT 칩 한 번으로 9편 판정과 9칸 게이지, 여러 OTT를 함께 고르면 조합 URL(?ott=netflix,tving)·기기 기억·링크 복사 ② "1곳 더 구독하면 새로 열리는 1위" 계산 ③ 봤어요·찜 1탭 체크(로그인 없이 이 기기에만) ④ 못 보는 작품의 대안 추천(디즈니+ → 「갯마을 차차차」 → 「핑계고」·「살롱드립」) ⑤ 최근작(2020~) 필터와 오늘 뭐 보지? 1편 뽑기 ⑥ K-드라마 질문 8개에서 1위가 8번 바뀌는 질문 보드 ⑦ AI 6곳의 표심 히트맵(갯마을 차차차는 6곳 중 5곳, 네이버 AI탭은 0회). 70쪽 정적 페이지 + 모바일 48px 접힘 필터 바.
>
> https://layr8x.github.io/genrank-ott/ · https://youtu.be/U5lJH3uP2yw
> #젠랭크 #GenRank #GenRank2027 #OTT #데이터 #프로덕트디자인

---

## 9. 제출 전 체크리스트

| 순서 | 할 일 | 상태 (2026-12-31) |
|---|---|---|
| 1 | `python3 scripts/build_fonts.py` → Pretendard 가변 woff2 1종 + OG용 정적 TTF 5종(400~800) | ☑ |
| 2 | `python3 scripts/build_site.py` → HTML 70쪽 + 404 + og 70장 + sitemap 70 | ☑ |
| 3 | `python3 scripts/test_fetch.py` → ALL TESTS PASSED | ☑ |
| 4 | `python3 scripts/screenshot_audit.py` → **320/320 통과** · 스크린샷 58장 · JS 오류 0 · 가로 넘침 0px(1440/1280/390/360/320) · 컨테이너 좌우 오차 0px · 모든 이미지 `complete && naturalWidth > 0` · 1차 화면 개발 용어 0 | ☑ |
| 5 | `grep -r "grk_" .` → 진짜 키 0건(예시 문자열뿐) | ☑ |
| 6 | **GenRank API 키 연결** → `fetch_genrank.py` → `build_dataset.py` → `build_site.py` → API v2 스냅샷(2026-12-31 확인, 엔드포인트 27개) · 질문 top3·브랜드 수 공개 페이지 대조 일치 · §3 문장 교체 | ☑ |
| 7 | **TMDB 키 연결** → OTT 실측 + 포스터(w500)·배경(w1280) 수집(42편 확보 / 2편 타이포그래피 프레임, 2026-12-31) · YouTube 무료 3편 별도 표시 · 라프텔 0편 한계 고지 | ☑ |
| 8 | GitHub 공개 저장소 `layr8x/genrank-ott` 푸시 → **커밋 주소** https://github.com/layr8x/genrank-ott/commit/4dd5d9e | ☑ |
| 9 | GitHub Pages 배포 → 라이브 URL HTTP 200 확인 (https://layr8x.github.io/genrank-ott/) · v8 라이브 캡처 `v8-live-desktop.png` · `v8-live-mobile-collapsed.png` · `v8-live-drawer-alt.png` · `v8-live-recent-watched.png` · `v8-live-drawer-watched.png` | ☑ |
| 10 | **시연 영상 v8 (1920×1080 · 30fps · 60.8초)** 제작 → `docs/demo/genrank_v8_demo_1080p.mp4` · **YouTube 전체 공개 업로드 완료 (2026-12-31) https://youtu.be/U5lJH3uP2yw** (oEmbed HTTP 200 · 제목 일치 · 공개 증빙 `docs/demo/_youtube_published.png`) · Drive 미리보기 https://drive.google.com/file/d/1j6BGEajwx32_uzCThtrr4ihJ6PTBfXpi/view | ☑ |
| 11 | 소개 글 3곳(X·스레드, 디스콰이엇/브런치, 커뮤니티 1곳) 게시 → 제출란에 주소 최대 3개 | ☐ |
| 12 | 공모전 폼에 작품 이름·설명·AI 도구·배포 URL·커밋 URL·시연 영상 URL·소개 글 URL 기입 → 제출 | ☐ |
| 13 | 최종 제출은 마감 **2027-01-11 23:59** 3시간 전까지. 1차 심사평이 나오면 1/12~1/15 하루 1회 재제출 | ☐ |


**v9 추가 확인 (2026-12-31 · 커밋 `86b7ea6`)**
- [x] 자동 감사 `python3 scripts/screenshot_audit.py` → **359/359 통과** · 스크린샷 68장 · JS 오류 0
- [x] 수치 독립 검증 `python3 scripts/verify_insights.py` → **57 checks · discrepancies 0** (data/dataset.json · data/availability.json 에서 재계산)
- [x] GenRank 원문 링크 HTTP 감사 `python3 scripts/verify_genrank_links.py` → **86/86 HTTP 200 · broken 0** (대조군 없는 slug 404) → `docs/screenshots/genrank-link-audit.json`
- [x] `git diff --stat -- data .github/workflows/weekly_refresh.yml` → **0줄 변경**
- [x] 라이브 배포: https://layr8x.github.io/genrank-ott/ HTTP 200 · Deploy GitHub Pages success · 라이브 캡처 `v9-live-*.png` 10장
- [ ] (선택) v9 재녹화 시연 영상 — 기존 YouTube v8 영상은 핵심 흐름은 맞지만 새 `03 AI 사각지대 진단` 과 새 첫 줄은 미포함

**v10 추가 확인 (2026-12-31 · 커밋 `e338795` · 사이트 코드 변경 0 · `data/`·`.github/` 0줄)**
- [x] README 최상단 50줄 보강 — 실제 화면 미리보기 4장+3장 · GenRank.com API 경로 표(베이스 `https://www.genrank.com/api/v2`, 7개 경로) · 로컬 실행 명령어 · 다시 찾아오는 이유(`localStorage` `gr-ott:otts`·`gr-ott:watched`·`gr-ott:wishlist` + 주간 자동 갱신) · `출처: GenRank.com`
- [x] `docs/screenshots/` 신규 PNG 7장 Git 추적: `home-desktop.png`(1440×900) · `ai-blindspot.png`(1440×1447) · `ai-blindspot-time.png`(1440×940) · `ai-blindspot-gap.png`(1440×1025) · `disney-alt.png`(1440×900) · `drawer-alt.png`(1440×900) · `mobile-collapsed.png`(780×1688 = 390×844 @2x) — Playwright 새 촬영 · JS 오류 0 · 가로 넘침 0px · 공개 URL HTTP 200
- [x] `python3 scripts/verify_insights.py` → **57 checks · discrepancies 0** (변경 없음 확인)
- [x] `data/`·`.github/` 61개 파일 md5 전후 동일 · `git show --stat e338795` = README 1 + PNG 7
- [x] 시연 영상 v10 `docs/demo/genrank_v10_demo_1080p.mp4` — ffprobe 1920×1080 · 30fps · H.264 High · yuv420p · 59.5초 · 1785프레임 · 11.8MB · 컨택트 시트 `_demo_v10_contact.jpg` 육안 검수(겹침·잘림·검은 화면 0) · Drive 비공개 업로드 완료
- [x] `docs/demo/_form_desc.txt` · `docs/demo/_form_tools.txt` v10 갱신 (글자 수 확인)
- [x] 라이브 배포: https://layr8x.github.io/genrank-ott/ HTTP 200 · Deploy GitHub Pages success (run 52949369983)
- [ ] **내일(2027-01-01 00:00 KST 이후) `genrank.com/ko-kr/contest` 재제출** — 오늘 제출 버튼은 누르지 않았다
- [ ] (사용자 승인 후) v10 영상 YouTube 전체 공개 업로드 → 제출란 영상 URL 교체

**데이터가 새 주(2026-54주)로 바뀌면 이 문안에서 함께 고칠 숫자**: ① 9편 중 국내 OTT 없음 "1편(11%)"과 「핑계고」 ② 넷플릭스 "7편"과 7편 목록 ③ 한 곳에서만 볼 수 있는 1위 "3편"(Breaking Bad·프렌즈·Our Planet) ④ 최소 구독 조합 "2곳(넷플릭스·티빙)" ⑤ 유튜브 무료 "1편(「핑계고」)" ⑥ OTT별 1위 편수(넷플릭스 7·왓챠 4·티빙 3·웨이브 2·쿠팡플레이 1·디즈니+ 0·라프텔 0) ⑦ K-드라마 질문 8개·1위 8번·질문별 1위(기프트·사내맞선·옷소매 붉은 끝동·모래시계·더 글로리·괴물·갯마을 차차차·오징어 게임) ⑧ 표심 숫자(갯마을 차차차 5/6, 비밀의 숲 Gemini 10·네이버 AI탭 0, 시그널 Gemini 11, Gemini 합계 65·10편 모두) ⑨ 작품 44편·페이지 71쪽(70+404)·OG 70장 ⑩ 포스터 42/44·미등록 2편 ⑪ `최근작(2020~)` 1위 3편·전체 16편 ⑫ 대안 추천(디즈니+ → 핑계고·살롱드립 / 넷플릭스 → 진격의 거인·스파이×가족). 전부 `data/dataset.json`·`data/availability.json` 에서 다시 뽑을 수 있다.
