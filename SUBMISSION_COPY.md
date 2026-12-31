# 《내 OTT 해지 영수증 — AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》 — GenRank.com 개발·영상 공모전 2027 제출 문안 (v13.1 · 2027-01-01)

> **붙여넣을 곳** https://www.genrank.com/ko-kr/contest → 개발 트랙 → 작품 제출
> **기준 데이터** GenRank.com 한국어 지수 **2026-53주** (에디션 2026-12-27, 방법론 v7.3) — GenRank API v2 스냅샷(2026-12-31 확인, `meta.confirmed_at 2026-12-31T00:19:06+09:00`) + TMDB/JustWatch 국내(KR) OTT 제공 정보(2026-12-31 확인) + OTT 공식 최저 유료 요금(2027-01-01 확인)
> **제출 마감** 2027-01-11(월) 23:59 · 결과 발표 2027-01-19(화) · 인기상 집계 2027-01-15(금) 18:00

## v13.1 현황 (2027-01-01 · 커밋 `2e3affe`)

- **커밋**: `2e3affeddd4cf4f2395fd403d2805ced6e66602e` (short `2e3affe`, 이전 `7318a47` = v13) — https://github.com/layr8x/genrank-ott/commit/2e3affeddd4cf4f2395fd403d2805ced6e66602e
- **라이브**: https://layr8x.github.io/genrank-ott/ (**HTTP 200**)
- **불변**: `data/*.json` · `.github/workflows/weekly_refresh.yml` **0줄 변경** (`data/`·`.github/` 61개 파일 md5 동일) · 사진 저장/공유 PNG 버튼 **0건**
- **검증**: `verify_receipt.py` **141,430 checks · discrepancies 0** (129개 상태 + 해지 시뮬 2,059조합 + **교체 처방·파레토 127조합** Python·독립 naive·Node(receipt.js) 삼중 검산) · `verify_insights.py` **57/0** · `verify_viral.py` **46/0** · `audit_v13.py` **264/264**(6해상도 넘침 0 · JS 오류 0 · 교체 처방·파레토 클릭 동작 · 첫 화면 `GenRank.com ↗` 링크) · `web/ npm run build` + `python3 scripts/build_site.py` 성공(HTML 70쪽 · sitemap 70)
- **시연 영상**: v13.1 60초 영상은 **아직 촬영·업로드하지 않음**(사용자 지시 — 완벽히 수정된 버전 확정 전 촬영 금지). 이전 공개 영상은 v8 데모 https://youtu.be/U5lJH3uP2yw (v8 UI 기준, oEmbed HTTP 200). 새 v13.1 영상 링크가 나오면 이 자리에 반영한다.
- **제출**: `genrank.com/ko-kr/contest` 는 **아직 제출하지 않음**(이번 지시 범위 = 1단계 완결까지).

### v13.1 핵심 변경 (실제 구현)

1. **127조합 자동 교체 처방** — `scripts/receipt.py` · `web/src/receipt.js` · `web/src/HeroApp.jsx`. 현재 조합(월 요금 `C` · 전체 44편 커버 `N` · AI 1위 `T`)보다 **① `C` 이하로 `N`보다 많이(`> N`)** 또는 **② `N` 이상 커버하며 더 싸게(`< C`)** 바꾸는 조합을 7곳 OTT **127개(2^7−1)** 안에서 전수 계산한다. 단순 해지(현재 조합의 부분집합)는 [해지해 보기]가 맡으므로 제외, AI 1위가 줄지 않는 후보를 우선한 뒤 **연 절약액 → 추가 커버 편수 → AI 1위 커버 → 적은 OTT 수 → 낮은 월 요금** 순으로 최고 효율 1개를 고른다.
   - 디즈니+(₩7,000·0/44) → **티빙**(₩5,500·17/44): **연 ₩18,000 절약 · +17편 · AI 1위 +3편** (`디즈니+ → 티빙 · 연 ₩18,000 절약 · +17편 · AI 1위 +3편`)
   - 예시 기본 티빙+디즈니+(₩12,500·17/44) → **넷플릭스**(₩7,000·25/44): **연 ₩66,000 절약 · +8편 · AI 1위 +4편**
   - 왓챠 → 넷플릭스: 연 ₩10,800 절약 · +8편 · AI 1위 +3편 · 웨이브 → 티빙: 요금 그대로 · +8편 · AI 1위 +1편
   - 영수증 안 **`교체 처방` 강조 줄 + `[이 조합 적용하기]` 1탭 버튼** → 실제 선택·`?ott=`·`localStorage gr-ott:otts` 즉시 반영
   - 이미 파레토 최적인 조합(넷플릭스 단독 · 티빙 단독 · 넷플릭스+티빙 · 넷플릭스+티빙+웨이브 · 넷플릭스+티빙+웨이브+왓챠 = 5개)은 **`동일 예산 최강 조합 ✓`** + `월 ₩7,000 이하에서 25편보다 많이 보는 조합이 없어요` 로 정직하게 표시(127개 선택 상태 중 교체 처방 120 · 파레토 최적 5)
   - 전체 7곳처럼 교체 후보가 없고 해지로만 줄어드는 조합은 교체 처방·파레토 ✓ 없이 기존 1줄 처방(`디즈니+·라프텔은 AI 추천 0편 — 해지하면 연 ₩202,800 절약`)만 표시
2. **파레토 최적 조합 미니 비교 6단계** — 영수증 바로 아래 접이식 `파레토 최적 조합 · 예산별 최다 커버 6단계`(기본 닫힘). 월 요금별 최다 커버 대표 단계를 실측으로 뽑았다: **`₩0 무료 1편 → ₩5,500 티빙 17편 → ₩7,000 넷플릭스 25편 → ₩12,500 넷플릭스+티빙 33편 → ₩18,000 넷플릭스+티빙+웨이브 35편 → ₩25,900 넷플릭스+티빙+웨이브+왓챠 36편`**(각 단계 `AI 1위 N/9` 병기). 단계를 누르면 그 조합(무료는 구독 없음)이 영수증에 즉시 적용되고 현재 단계는 `is-cur`/`aria-pressed="true"`로 강조된다.
3. **공짜 점수 2개 복원** — ⑴ 영수증 바닥 `출처:` 의 **`GenRank.com 2026-53주 ↗`** 가 클릭 가능한 실제 링크(`https://www.genrank.com/ko-kr`, 2027-01-01 브라우저 확인 HTTP 200, `target="_blank" rel="noopener noreferrer"`; `/ko-kr/rankings` 는 404라 쓰지 않음) ⑵ `<title>` · `meta description` · h1 아래 부제(`구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에`) · 시각 맥락(`2026 53주차 · 12.27 · AI 6곳`)에 **`AI 6곳`** 키워드 복원.
4. **첫 화면 컴팩트** — 교체 처방 줄(+42px)이 들어가도록 데스크톱·모바일 간격을 조여 **영수증 전체 + 파레토 알약이 1440×900 · 390×844 첫 화면 폴드 안**에 들어온다(데스크톱 영수증 bottom 861 · 알약 867~899 ≤ 900, 모바일 영수증 bottom 800 · 알약 806~840 ≤ 844). 예시 띠 문구를 `티빙+디즈니+ 구독 중 가정 — 위 칩 누르면 내 영수증`으로 줄여 모바일 1줄.

---

## 1. 작품 이름

| 입력란 | 값 |
|---|---|
| **작품 이름** | `내 OTT 해지 영수증 — AI 6곳 추천 기준 해지·교체 시뮬레이터` |
| (짧은 이름 — 상단 바 워드마크) | `내 OTT에 있나?` |
| (부제 — 서비스 이름) | `AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?` |

## 2. 한 줄 요약

**기본 (한 문장)**
> GenRank.com 한국어 지수에서 AI 6곳이 1위로 뽑은 9편(전체 44편)을 내 OTT와 겹쳐, 구독을 해지·교체하기 직전 30초에 연 낭비액·편당 가격·교체 처방을 감열지 영수증으로 뽑아 주는 정적 웹 서비스.

**짧은 버전 (30자 안팎)**
> 내 OTT 해지 영수증 — AI 6곳 1위 9편, 내 OTT에서 몇 편 보나?

## 3. 제출 폼에 입력할 값 (v13.1)

| 필드 | 입력 값 |
|---|---|
| 작품 이름 | `내 OTT 해지 영수증 — AI 6곳 추천 기준 해지·교체 시뮬레이터` |
| GitHub 커밋 주소 | `https://github.com/layr8x/genrank-ott/commit/2e3affeddd4cf4f2395fd403d2805ced6e66602e` (v13.1 기능 커밋 — 문서 갱신 커밋이 뒤에 붙으면 그 최신 커밋으로 대체 가능) |
| 배포 주소 | `https://layr8x.github.io/genrank-ott/` |
| 시연 영상 | `https://youtu.be/U5lJH3uP2yw` (v8 기존 영상) — **v13.1 새 영상은 미촬영 · 링크 확정 후 교체** |
| 설명 (≤2,000자) | `docs/demo/_form_desc.txt` — **1,998 / 2,000자** (v13.1 문안) |
| AI 도구·자료 (≤500자) | `docs/demo/_form_tools.txt` — **498 / 500자** |

`_form_desc.txt` 요지: 첫 화면 영수증 · [해지해 보기] 원클릭 해지 시뮬(연 ₩84,000 절약 · 잃는 AI 1위 0편 / 넷플릭스 7편) · [교체 처방] 127조합 전수 실측(디즈니+→티빙 연 ₩18,000·+17편 / 티빙+디즈니+→넷플릭스 연 ₩66,000·+8편 / 파레토 최적 5개는 동일 예산 최강 조합 ✓) · 파레토 최적 조합 6단계 · 부록 4탭 · GenRank.com API 7경로 · 실행·검증 수치.

## 4. 사용한 GenRank.com API 경로 (`scripts/fetch_genrank.py` 기준)

베이스 **`https://www.genrank.com/api/v2`** — 전부 `GET`, `language=ko`. 호출은 빌드할 때 Python으로만 하고 브라우저는 GenRank.com을 부르지 않는다(키 노출 0). 수집 주기 매주 월요일 06:00 KST — `.github/workflows/weekly_refresh.yml`(`cron: "0 21 * * 0"` UTC)이 `/runs`로 새 주를 확인하고 아래 경로를 다시 읽어 `data/snapshots/` → `data/dataset.json` → `scripts/build_site.py` → GitHub Pages 자동 배포.

| 메서드 · 경로 | 용도 | 결과가 쓰이는 곳 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주 측정이 `completed` 인지 확인 | `meta.week_start` |
| `GET /models?language=ko&scope=national` | AI 6곳 측정 패널 이름·가중치 | 편향 지수 표·히트맵 열 |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 9개 분야 1~5위 + 지난주 순위 | 홈 1위 9편(부록 ①) · 전체 44편 · WoW 급변 보드 · 분야·OTT·작품 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 분야별 질문 목록 | 부록 ② 질문 8개 보드 |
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
python3 scripts/verify_receipt.py    # 141,430 checks · 0 — 영수증 129상태 + 해지 시뮬 2,059조합 + 교체 처방·파레토 127조합 삼중 검산
python3 scripts/verify_insights.py   # 57 checks · 0
python3 scripts/verify_viral.py      # 46 checks · 0
python3 scripts/audit_v13.py         # 264/264 — 6해상도 넘침 0 · 교체 처방·파레토 클릭 동작 (playwright)
curl -sI https://layr8x.github.io/genrank-ott/ | head -1   # 배포 확인 → HTTP/2 200
```

## 6. 캡처 (`docs/screenshots/`, v13.1 재촬영 · `read_file` 육안 검수)

- 첫 화면: `home-desktop.png`(1440×900) · `mobile-receipt.png`(390×844 @2x) · `v13-first-mobile-360.png`(360×800)
- 교체 처방·파레토: `v131-swap-applied-netflix.png`(티빙+디즈니+ → [적용] → 넷플릭스 · 동일 예산 최강 조합 ✓) · `v131-pareto-open-desktop.png` · `v131-pareto-open-mobile.png`
- 해지 시뮬: `v13-sim-disney-desktop.png` · `v13-sim-disney-mobile.png` · `v13-sim-netflix-desktop.png` · `v13-applied-tving.png`
- 영수증 상태: `receipt-disney-waste.png` · `receipt-tving-disney.png` · `receipt-all7.png` · `v13-none.png` · `receipt-empty.png` · `mobile-receipt-disney.png` · `mobile-receipt-all7.png`
- 부록: `v13-appendix-proof-desktop.png` · `v13-appendix-bias-desktop.png` · `v13-appendix-weekly-desktop.png` · `v13-appendix-source-desktop.png` · `v13-appendix-proof-mobile.png` · `v13-appendix-weekly-mobile.png` · `v13-drawer-genrank.png`
- 감사 리포트: `docs/screenshots/audit-v13-report.json` (version `v13.1` · 264/264)

## 7. 제출 이력·점수 (실측 기록)

- 2026-12-31 11:21 v8 최초 제출 → 51.7/80
- 2026-12-31 17:52 v9 재제출(오타 패치) → 53.6/80 (v9 기준 항목: 독창성 1.5 · 데이터의 새 쓰임 4.7 · 사용자와 문제 6.7 · 핵심 기능 9.7 · 디자인 7.3 · 검색 노출 10.0 · GenRank.com 연결 9.2 · 안정성 4.5)
- v13(2027-01-01 03:43 · 커밋 `7318a47`) 배포 — 미제출
- **v13.1(2027-01-01 · 커밋 `2e3affe`) 배포 — 미제출(사용자 지시로 제출·영상 보류)**
- 이전 버전(v10 · v9 · v8)의 긴 문안·기록은 git 히스토리(`git show 7318a47:SUBMISSION_COPY.md`)에 그대로 남아 있다.
