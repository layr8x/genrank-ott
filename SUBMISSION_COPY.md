# 《내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터》 — GenRank.com 개발·영상 공모전 2027 제출 문안 (v13.2 · 2027-01-01)

> **붙여넣을 곳** https://www.genrank.com/ko-kr/contest → 개발 트랙 → 작품 제출
> **기준 데이터** GenRank.com 한국어 지수 **2026-53주** (에디션 2026-12-27, 방법론 v7.3) — GenRank API v2 스냅샷(2026-12-31 확인, `meta.confirmed_at 2026-12-31T00:19:06+09:00`) + TMDB/JustWatch 국내(KR) OTT 제공 정보(2026-12-31 확인) + OTT 공식 최저 유료 요금(2027-01-01 확인)
> **제출 마감** 2027-01-11(월) 23:59 · 결과 발표 2027-01-19(화) · 인기상 집계 2027-01-15(금) 18:00

## v13.2 현황 (2027-01-01 · 커밋 `5b2fffb`)

- **커밋**: `5b2fffb1d11e036c5d84bbdf8d92b13df054dbf7` (short `5b2fffb`, 이전 `9b1edb8` = v13.1 문서) — https://github.com/layr8x/genrank-ott/commit/5b2fffb1d11e036c5d84bbdf8d92b13df054dbf7
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP 200** — 배포 후 `curl -sI` 확인)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (`data/`·`.github/` 61개 파일 md5 동일) · 사진 저장/공유 PNG 버튼 **0건**
- **검증**: `verify_receipt.py` **192,792 checks · discrepancies 0** (129개 상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + **내 OTT 변동 129상태 + 저장 스냅샷 비교 16,641쌍** Python·독립 naive·Node(receipt.js) 삼중 검산) · `verify_insights.py` **57/0** · `verify_viral.py` **46/0** · `audit_v13.py` **330/330**(6해상도 넘침 0 · JS 오류 0 · 저장/비교·내 OTT 변동 클릭·해지 절약 우선·파레토 라벨·시뮬 중복 숨김·첫 화면 폴드) · `verify_genrank_links.py` **86/86 HTTP 200** · `web/ npm run build` + `python3 scripts/build_site.py` 성공(HTML 70쪽 · sitemap 70)
- **시연 영상**: v13.2 60초 영상은 **아직 촬영·업로드하지 않음**(사용자 지시 — 배포·검증·캡처 보고 후 승인 대기). 이전 공개 영상은 v8 데모 https://youtu.be/U5lJH3uP2yw (v8 UI 기준, oEmbed HTTP 200). 새 v13.2 영상 링크가 나오면 이 자리에 반영한다.
- **제출**: `genrank.com/ko-kr/contest` 는 **아직 제출하지 않음**(v13.2 배포·검증·캡처 보고 후 사용자 승인 대기).

### v13.2 핵심 변경 (v9 공식 감점 3가지 + v13.1 미세 흠 전부 해결)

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

### v13.1 유지 기능 (회귀 없음 — audit_v13 330/330)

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

## 3. 제출 폼에 입력할 값 (v13.2)

| 필드 | 입력 값 |
|---|---|
| 작품 이름 | `내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터` |
| GitHub 커밋 주소 | `https://github.com/layr8x/genrank-ott/commit/5b2fffb1d11e036c5d84bbdf8d92b13df054dbf7` (v13.2 기능 커밋 — 문서 갱신 커밋이 뒤에 붙으면 그 최신 커밋으로 대체 가능) |
| 배포 주소 | `https://layr8x.github.io/genrank-ott/` |
| 시연 영상 | `https://youtu.be/U5lJH3uP2yw` (v8 기존 영상) — **v13.2 새 영상은 미촬영 · 링크 확정 후 교체** |
| 설명 (≤2,000자) | `docs/demo/_form_desc.txt` — **1,995 / 2,000자** (v13.2 문안) |
| AI 도구·자료 (≤500자) | `docs/demo/_form_tools.txt` — **498 / 500자** |

`_form_desc.txt` 요지: 첫 화면 영수증 · 저장 상태·지난주 대비 변동 띠(「✓ 이 브라우저에 저장됨 · 지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」 · 「이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2」 · 0편이면 「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」) · [해지해 보기] 원클릭 해지 시뮬 · [교체 처방] 127조합 전수 실측 + 전체 7곳 「해지 절약 우선」 · 파레토 최적 조합 6단계(무료 AI 1위 1편 vs 전체 N/44편) · 부록 「판정 근거 데이터 (심사·검증용 원본)」 4탭 · GenRank.com API 경로 · 실행·검증 수치.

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
python3 scripts/verify_receipt.py    # 192,792 checks · 0 — 영수증 129상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 + 내 OTT 변동 129상태 + 저장 비교 16,641쌍 삼중 검산
python3 scripts/verify_insights.py   # 57 checks · 0
python3 scripts/verify_viral.py      # 46 checks · 0
python3 scripts/audit_v13.py         # 330/330 — 6해상도 넘침 0 · 저장/비교·내 OTT 변동 클릭·해지 절약 우선·파레토 라벨·시뮬 중복 숨김·폴드 (playwright)
curl -sI https://layr8x.github.io/genrank-ott/ | head -1   # 배포 확인 → HTTP/2 200
```

## 6. 캡처 (`docs/screenshots/`, v13.2 재촬영 · `read_file` 육안 검수)

- 첫 화면: `home-desktop.png`(1440×900) · `mobile-receipt.png`(390×844 @2x) · `v13-first-mobile-360.png`(360×800 @2x)
- **저장 상태·지난주 대비 내 OTT 변동 띠**: `v132-saved-compare.png`(티빙+디즈니+ → 디즈니+ 끄기 → 「지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」) · `v132-mobile-saved.png`(모바일 같은 상태) · `v132-wow-zero.png`(쿠팡플레이 단독 → 「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」) · `v132-wow-jump.png`(띠 클릭 → 부록 주간 #wow · 「슈츠」 강조)
- **v13.1 미세 흠 청소**: `v132-savefirst-all7.png`(전체 7곳 「해지 절약 우선」) · `v131-pareto-open-desktop.png` / `v131-pareto-open-mobile.png`(파레토 라벨 — 무료 AI 1위 1편 vs 전체 N/44편) · `v132-sim-pareto-hidden.png`(해지 시뮬 중 파레토 ✓·교체 처방 숨김)
- **부록 「판정 근거 데이터 (심사·검증용 원본)」**: `v132-appendix-head.png` · `v132-appendix-labels.png` · `v13-appendix-proof-desktop.png` · `v13-appendix-bias-desktop.png` · `v13-appendix-weekly-desktop.png` · `v13-appendix-source-desktop.png` · `v13-appendix-proof-mobile.png` · `v13-appendix-weekly-mobile.png` · `v13-drawer-genrank.png`
- 교체 처방·해지 시뮬·영수증 상태: `v131-swap-applied-netflix.png` · `v13-sim-disney-desktop.png` · `v13-sim-disney-mobile.png` · `v13-sim-netflix-desktop.png` · `v13-applied-tving.png` · `receipt-disney-waste.png` · `receipt-tving-disney.png` · `receipt-all7.png` · `v13-none.png` · `receipt-empty.png` · `mobile-receipt-disney.png` · `mobile-receipt-all7.png`
- 감사 리포트: `docs/screenshots/audit-v13-report.json` (version `v13.2` · 330/330) · `docs/screenshots/genrank-link-audit.json` (86/86 HTTP 200)

## 7. 제출 이력·점수 (실측 기록)

- 2026-12-31 11:21 v8 최초 제출 → 51.7/80
- 2026-12-31 17:52 v9 재제출(오타 패치) → 53.6/80 (v9 기준 항목: 독창성 1.5 · 데이터의 새 쓰임 4.7 · 사용자와 문제 6.7 · 핵심 기능 9.7 · 디자인 7.3 · 검색 노출 10.0 · GenRank.com 연결 9.2 · 안정성 4.5)
- v13(2027-01-01 03:43 · 커밋 `7318a47`) 배포 — 미제출
- v13.1(2027-01-01 · 커밋 `2e3affe`) 배포 — 미제출(사용자 지시로 제출·영상 보류)
- **v13.2(2027-01-01 · 커밋 `5b2fffb`) 배포 — 미제출(사용자 지시로 제출·영상 보류)**
- 이전 버전(v10 · v9 · v8)의 긴 문안·기록은 git 히스토리(`git show 9b1edb8:SUBMISSION_COPY.md`)에 그대로 남아 있다.
