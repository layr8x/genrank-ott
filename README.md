# 1위인데, 못 봅니다

> **AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?**
> GenRank.com 한국어 지수에서 AI 6곳이 1위로 뽑은 드라마·애니·예능을, 내가 가진 OTT(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔)에서 **지금 볼 수 있는지** 가려 주고, 볼 수 있으면 **▶ 바로 보기**로 잇는 정적 웹 서비스. GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작.

- 라이브: `https://layr8x.github.io/genrank-ott/` (GitHub Pages, HTTP 200 · 2026-12-30 07:18 KST 확인)
- 스크린샷: [`docs/screenshots/`](docs/screenshots) — 390px 모바일 · 320px · 1280px 데스크톱 · 심야 상영관(다크) 모드 · 서랍 · 히트맵 · 질문 보드 · 한계가치 계산기 · 404 · 생성한 성적표 PNG(`23-share-ticket-netflix.png` · `23b-share-ticket-netflix-tving.png`) · 라이브 실측 화면(`40-live-real-desktop.png` · `41-live-real-mobile.png` · `42-live-real-desktop-data.png` …)까지 59장
- 영상 트랙 대본: [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md) · 개발 트랙 시연 영상 스토리보드: [`DEMO_VIDEO_STORYBOARD.md`](DEMO_VIDEO_STORYBOARD.md) · 제출 문안: [`SUBMISSION_COPY.md`](SUBMISSION_COPY.md)

![홈 — 1280px](docs/screenshots/01-desktop-home-hero.png)

## 누가, 언제, 왜 여는가

- **금요일 밤 10시, 소파.** "뭐 보지" 하며 AI에게 물어본 1위 작품이 국내 OTT에 없는 경우가 있다.
- **OTT 앱을 켜기 직전.** 첫 화면에서 내 OTT를 한 번 누르면 바로 답이 나온다.
- **다시 오는 이유.** GenRank 한국어 지수는 매주 월요일 새 측정이 나온다. 이 서비스는 매주 월요일 06:00 KST에 다시 배포되고, "이번 주 1위가 바뀐 곳"과 "내 OTT에서 새로 볼 수 있게 된 1위"가 목록에 표시된다.

## 지금 되는 것

| 기능 | 화면·동작 |
|---|---|
| 내 OTT 선택 | 극장 선택 탭 같은 칩 7곳 + "다 없다", 여러 개 선택 가능, `localStorage`(`gr-ott:otts`)에 저장 |
| **9석 미니 좌석표(SCREEN 01)** | 히어로 오른쪽 예매 현황판 — 스크린 곡선 아래 3×3 좌석 9개(각 좌석 = 이번 주 1위 1편, A1~C3). OTT를 누르면 좌석이 실시간으로 다시 칠해진다(틸=볼 수 있음 / 레드=무료 공개 / 그레이 ✕=못 봄). **좌석을 누르면 그 작품 상세 서랍이 열린다** |
| 즉시 판정 | **볼 수 있음 / 무료 / 못 봄** 3색 상태 점과 좌석 색 — 서로 배타적이라 9석 = 볼 수 있음 + 무료 + 못 봄. 목록은 볼 수 있음 → 무료 → 못 봄 순 |
| 현황판 집계 | 이번 주 1위 9편(모든 1~5위 44편) 기준 3개 숫자(볼 수 있음 / 못 봄 / 무료)와 비율 막대·한 줄 요약이 선택에 따라 즉시 다시 계산. 기본(OTT 미선택) **8·0·1** → 넷플릭스 **7·0·2** → 다 없다 **0·0·9** |
| **내 성적표 입장권 저장** | 미리보기 캔버스가 선택에 따라 실시간으로 다시 그려지고, **"성적표 이미지 저장"** 한 번으로 **1080×1350 PNG**(쿨그레이 바탕 + 흰 입장권: `SCREEN 01` 짙은 헤더 · 대형 `N편 못 봄` · 9석 미니 좌석표 · 9편 상영 목록 · 절취선 · 바코드 · `출처: GenRank.com` + 사이트 주소)를 내려받는다(`genrank-ott-ticket-{ott}.png`). **"성적표 문구 복사"**는 X·인스타·스레드에 붙여 넣을 같은 내용의 글. 모바일은 `navigator.share` 파일 공유 버튼이 추가로 뜬다 |
| **OTT 1개 더 구독하면?** | 지금 고른 OTT를 기준으로 **안 쓴 OTT마다 "+N편 새로 열림"(1위 9편 기준 · 1~5위까지 +M편)**을 계산해 순위로 늘어놓는다. 줄을 누르면 그 자리에서 추가→전광판·티켓·칩이 동시에 갱신되고, 구독 중 칩의 `×`로 빼면 되돌아간다. 맨 아래 "OTT에 있는 1위 8편을 다 보려면 최소 2곳(넷플릭스·티빙)" |
| 상태 필터 | 전체 · 볼 수 있음 · 못 봄 · 무료 (탭마다 개수) |
| 분야 필터 | 전체 · 한국드라마 · 해외시리즈 · 애니 · 예능·다큐 |
| 범위 전환 | **1위만 9편** ↔ **1~5위까지 44편** |
| 이번 주 발견 | "9편 중 1편은 국내 OTT 어디에도 없습니다 — 「핑계고」는 어디에도 없음" |
| ▶ 바로 보기 | 해당 OTT 검색 주소로 새 창 이동(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔·유튜브) |
| 어디서 보기(서랍) | 판정, OTT별 제공(구독 포함·무료·시청 메모), 6곳 표심, 시즌·화수 메모, GenRank 원문 링크, TMDB/JustWatch 확인일 |
| **AI 6곳 표심 히트맵** | K-드라마 상위 10개 × AI 6곳 언급 수를 틸 단색 5단계(0회는 빈칸)로. **열 머리를 누르면** 그 AI의 표심, **작품 이름을 누르면** 그 작품의 6곳 표심이 한 줄로 열린다. **"불일치 순"** 정렬은 0회가 많은 작품을 위로 |
| **질문별 1위 역전 보드** | 질문 8개 타일(Q01~Q08)에 그 질문의 1위 이름이 8개 다 다르게 박혀 있고, 타일을 누르면 상위 3위 포디엄과 "종합 1위 「갯마을 차차차」는 이 질문에서 3위 / Q07에선 1위"가 열린다. 8개 패널 전부 첫 HTML에 들어 있다 |
| 빈 결과 처리 | 예: 디즈니+에는 1위·2~5위 모두 0편(TMDB KR 기준) → 안내 문구 |
| 극장 모드(다크) | 헤더의 `극장 모드` 토글 — 기본은 화이트 예매 앱, 켜면 상영관 안 어둠(`#0D0F12`), `localStorage` 저장 |
| 작품 페이지 에디토리얼 시트 | 「왜 1위였나」 — 순위·점수 / 지난주 대비 / 질문 합산 실제 값 + 작품 링크 복사 · X 공유 버튼 |
| 페이지별 SEO | 70개 주소: 홈, 카테고리 9, 작품 44, OTT 7, 질문 9 · 페이지마다 title·description·og:image(1200×630 PNG)·canonical·JSON-LD |
| 출처 표기 | 모든 페이지 푸터에 **출처: GenRank.com** (눈에 보이는 텍스트) + 측정 주 + 원문 링크 · 입장권 PNG에도 `출처: GenRank.com`과 사이트 주소 |

### 데이터 상태 (정직하게)

| 데이터 | 지금 상태 | 출처 |
|---|---|---|
| 순위·점수·질문·6곳 언급 수 | **실측 — GenRank API v2 스냅샷** (2026-53주, 에디션 2026-12-27, 방법론 v7.3, 수집 2026-12-30, 호출 29회·엔드포인트 27개) | `data/snapshots/2026-12-27.json` · `meta.genrank_source = "api-snapshot"` |
| OTT 제공 정보 | **실측 — TMDB API(JustWatch) 국내(KR)** (확인일 2026-12-30) · 44편 중 36편 확인, 8편 "확인 안 됨" | `data/availability.json` · `meta.availability_source = "tmdb"` |

- 상단 공지 바: `실측 · GenRank.com API 2026-53주 스냅샷과 TMDB 국내 제공 정보로 만들었습니다.`
- 질문별 상위 3개·브랜드 수(57·58·51·36·81·55·68·49)·6곳 언급 수(첫 행 [8,9,4,5,7,0])는 GenRank.com 공개 페이지(2026-12-30)와 대조해 일치를 확인했다.
- **한계 셋**: ① TMDB/JustWatch 국내 제공처 목록에 **라프텔·유튜브**가 없어 라프텔은 0편으로 표시되고 유튜브 무료 공개는 잡히지 않는다(무료 좌석 0편). ② TMDB에서 작품을 찾지 못한 8편(「사랑은 계속될 거야 어디까지나」·「스파이×가족」·「약사의 혼잣말 3기」·「짠한형 신동엽」·「유 퀴즈 온 더 블록」·「플래닛 어스 2」·「플래닛 어스」·「넷플릭스」)은 화면에 **"확인 안 됨"**으로 표시하고 없음으로 세지 않는다 — 1위 9편은 9편 모두 확인됐다. ③ 제공 정보는 확인일 기준이며 바뀔 수 있다. **실측이 아닌 값을 실측인 척하지 않는다.**
- AI 6곳 표심(모델별 언급 수)과 질문별 상위 3개는 지금 **K-드라마만** 받는다(다른 8개 카테고리는 질문 결과가 없고, 없는 데이터는 지어내지 않는다).
- "1위"는 품질·판매 순위가 아니라 "AI 6곳이 그 카테고리 질문들에서 가장 자주·앞서 언급한 작품"이다. 점수는 상한이 없어 같은 카테고리·같은 주 안에서만 비교한다.

### 이번 주(2026-53) 찾은 사실 — 화면에 박은 수치

- AI 6곳이 1위로 뽑은 **9편 중 1편(11%)**은 국내 OTT 어디에도 없다: 「핑계고」(토크쇼 1위). 나머지 8편은 모두 국내 OTT에서 볼 수 있다 — 「갯마을 차차차」 넷플릭스·티빙, 「언내추럴」 넷플릭스·티빙·웨이브·왓챠, 「강철의 연금술사: BROTHERHOOD」 티빙·쿠팡플레이·왓챠, 「런닝맨」 넷플릭스·왓챠.
- **넷플릭스 하나로 9편 중 7편**. 한 곳에서만 볼 수 있는 1위 3편(Breaking Bad·프렌즈·Our Planet, 모두 넷플릭스).
- **이번 주 1위가 바뀐 카테고리**: K-드라마 — 오징어 게임(지난주 1위) → 갯마을 차차차.
- **K-드라마 질문 8개에서 1위는 8번 모두 달랐다.** 1위: 기프트(요즘 방영), 사내맞선(로코), 철인왕후(사극), 모래시계(역대), 더 글로리(정주행), 괴물(스릴러), 갯마을 차차차(힐링), 오징어 게임(글로벌).
- **OTT 1개 더 구독하면?** 넷플릭스만 쓰면 1위 7편을 보고 2편(「강철의 연금술사: BROTHERHOOD」·「핑계고」)을 못 본다. 다음 한 곳은 **티빙/왓챠/쿠팡플레이 각 +1(「강철의 연금술사: BROTHERHOOD」)**. OTT에 있는 1위 8편을 모두 보려면 최소 **2곳(넷플릭스·티빙)** — 나머지 1편(핑계고)은 국내 OTT에 없다.
- K-드라마 상위 10개 표심: 「갯마을 차차차」는 6곳 중 5곳이 언급(네이버 AI탭 0회), 「시그널」은 Gemini 11회, 「비밀의 숲」은 Gemini 10회·네이버 AI탭 0회. Gemini는 이 10편에서 합쳐 65회 · 10편 모두에서 언급.

## 실행해 보기

정적 사이트라 빌드 도구가 없어도 된다. Node.js 없이 Python 3.12만 쓴다.

```bash
cd contests/genrank-ott
python3 -m http.server 8000      # http://localhost:8000
```

다시 빌드:

```bash
python3 scripts/build_dataset.py   # 스냅샷·TMDB → data/dataset.json
python3 scripts/build_fonts.py     # 글자 서브셋 → assets/fonts/*.woff2 + OG용 TTF
python3 scripts/build_site.py      # dataset.json → HTML 70쪽 + og/*.png + sitemap.xml + robots.txt
python3 scripts/screenshot_audit.py   # Playwright: 390/320/1280·다크 검수 + 스크린샷 + 오버플로 검사
python3 scripts/test_fetch.py      # 실측 수집 스크립트 목 서버 테스트 (네트워크·키 불요)
python3 scripts/fetch_genrank.py --selftest
python3 scripts/fetch_tmdb.py --selftest
```

의존성: `pillow`(og 이미지), `playwright`(검수 선택). 사이트 자체는 의존성 0.

## 실측 수집 (이미 연결됨)

1. **GenRank API 키** — https://www.genrank.com/api-key (Google 로그인 → 키 `grk_…` 는 한 번만 표시). 한도 10회/분 · 100회/일 · 1,000회/월, **일요일 KST엔 10회/분 · 100회/일**.
2. **TMDB API 키** — https://www.themoviedb.org/settings/api (무료).
3. 키는 GitHub Actions Secrets(`GENRANK_API_KEY`, `TMDB_API_KEY`)에만 있고 저장소에 없다. 로컬 실행용 `.env.example` → `.env` 는 커밋하지 않는다.
4. 실행:

```bash
export GENRANK_API_KEY=grk_...
export TMDB_API_KEY=...
python3 scripts/fetch_genrank.py --discover "드라마"   # 카테고리 key 확인
python3 scripts/fetch_genrank.py                      # data/snapshots/{week_start}.json + latest.json
python3 scripts/fetch_tmdb.py                         # data/availability.json (KR), match.json 의 tmdb_id 채움
python3 scripts/build_dataset.py && python3 scripts/build_site.py
```

- `fetch_genrank.py` 는 **일요일 KST 에는 실행을 거부**한다(측정일·저한도). 필요하면 `--force`.
- `fetch_genrank.py` 는 `/questions/{slug}/results`의 4주 `cells_4w`(모델 가중 언급 수 우선)로 질문별 상위 3개를, 결과 응답의 `entities` 수로 브랜드 수를, `/categories/{key}/matrix`의 `rows[].cells[].mentions`로 6곳 표심을 읽는다.
- `build_dataset.py` 는 `data/snapshots/latest.json`(API 스냅샷) → `data/availability.json`(TMDB) → 없으면 `data/source/*` 순으로 읽는다.
- `fetch_tmdb.py` 는 `match.json` 에 tmdb_id 가 없으면 `/search` 를 불러 제목+연도가 강하게 일치하는 것만 채운다(괄호 설명·방송사 접두어·× 를 뗀 제목 변형으로도 재검색). 못 찾은 작품은 `data/unmatched.json` 에 남기고 화면에는 "확인 안 됨"으로 표시한다.
- rent/buy(대여·구매)는 이 서비스의 질문("내 구독 OTT에 있나")과 달라 offers 에 넣지 않는다. 필요하면 `fetch_tmdb.py` 의 `KIND_KEEP` 에 추가.

## 배포

### GitHub Pages

1. 공개 저장소 `layr8x/genrank-ott` (이 폴더가 푸시되어 있다).
2. Settings → **Pages → Build and deployment → Source: GitHub Actions**.
3. Secrets 에 `GENRANK_API_KEY`, `TMDB_API_KEY` 가 들어 있다.
4. `scripts/build_site.py` 의 `PUBLIC_ORIGIN` = `https://layr8x.github.io/genrank-ott`. 내부 링크는 전부 상대 경로다.
5. main 에 푸시하면 `deploy.yml` 이 커밋된 사이트를 그대로 배포한다. `Weekly refresh · Monday 06:00 KST` → Run workflow 로 수동 실행도 된다.

### 주간 자동 갱신 — `.github/workflows/weekly_refresh.yml`

- `cron: "0 21 * * 0"` = **UTC 일요일 21:00 = KST 월요일 06:00**. 일요일 KST 수집을 피한다(한도 10/분·100/일).
- 흐름: `fetch_genrank.py` → `fetch_tmdb.py` → `build_dataset.py` → `build_site.py` → 데이터 커밋 → Pages 배포. 수집이 실패해도 이전 스냅샷으로 빌드·배포하고, 작업은 실패로 끝나 GitHub 알림이 간다.
- API 호출: 주 1회 약 29콜(질문별 결과 8개 차감 포함). ETag(`If-None-Match`)로 304 면 본문을 다시 받지 않는다.
- 브라우저에서는 GenRank/TMDB 를 **호출하지 않는다**(키 노출 0, CORS 없음). 수집은 빌드 시점에만.

## 쓴 GenRank.com API 경로 (v2, 전부 GET · `language=ko`)

| 경로 | 쓰임 | 결과를 어디에 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주가 `completed` 인지 확인 | `meta.week_start` |
| `GET /models?language=ko&scope=national` | 측정 패널 6곳 이름·가중치 | `meta.panel` |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 카테고리 순위(1~5위 저장, 지난주 순위 포함) | `categories[].top`, 카테고리·작품·OTT 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 질문 목록·질문 랭킹 점수 | `categories[].questions[]`, `/q/` 페이지 |
| `GET /questions/{slug}/results?language=ko` | 4주 `cells_4w` 가중 합산으로 질문별 상위 3개·브랜드 수 | `questions[].top3`, `questions[].brands` |
| `GET /categories/{key}/matrix?language=ko&limit=10` | 표면(모델)별 4주 언급 수 | `categories[].model_mentions` (6곳 표심 표) |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 카테고리 key 확인 | 터미널 출력 |

- 카테고리 key 9개: `content-tv-kdramas`, `content-tv-drama`, `content-tv-comedy`, `content-tv-jdramas`, `content-tv-anime`, `content-tv-reality`, `content-tv-talk`, `content-tv-docseries`, `content-tv-variety`.
- 원문 링크: 카테고리 `https://www.genrank.com/ko-kr/c/{key}`, 엔티티 `https://www.genrank.com/ko-kr/e/{slug}`.

## 페이지·주소

| 주소 | 수 | 내용 |
|---|---|---|
| `/` | 1 | 히어로 · OTT 칩 · 전광판 · 내 성적표 저장(캔버스 미리보기·PNG·문구 복사) · 이번 주 발견 · OTT 1개 더 구독하면?(한계가치 계산기) · 필터 · 티켓 목록 · 6곳 표심 히트맵 · 질문별 1위 역전 보드 · 데이터 안내 |
| `/c/{key}/` | 9 | 카테고리 1~5위, 질문별 1위(K-드라마), 6곳 표심 표 |
| `/w/{slug}/` | 44 | 작품 상세: 판정 · OTT별 보기 · 표심 · 출처 |
| `/ott/{ott}/` | 7 | OTT별 "볼 수 있는 1위 / 없는 1위 / 2~5위" |
| `/q/content-tv-kdramas/` · `/q/content-tv-kdramas-{1..8}/` | 9 | 질문 8개 목록과 질문별 상위 3개 |
| `sitemap.xml`, `robots.txt`(Allow + Sitemap), `404.html` | | |
| `og/*.png` | 70 | 1200×630 공유 그림 (페이지마다 문구 다름) |

- 첫 HTML 에 본문이 전부 들어 있다(SSG). JS 는 필터·서랍·테마만 한다. JS 없이도 1위 9편·OTT별 페이지가 보인다.
- `robots.txt` 는 `Allow: /` 이고 `noindex` 없음.

## 디자인

- **컨셉: 리얼 멀티플렉스 예매 보드 — CGV·메가박스 상영관/회차/좌석 UI.**
  - **단일 가로폭(Container Alignment)**: 상단 공지 바 · 헤더 · 히어로 · 상영시간표 · 관 추가 · 성적표 · 6곳 표심 · 데이터 · 푸터 · 안쪽 페이지 전부가 하나의 컨테이너 `--wrap: 1120px`(`padding-inline: 24px`, 모바일 `16px`) 안에서 좌/우 엣지가 1px도 어긋나지 않는다. Playwright 실측 — 1280: `104 / 1176` · 1440: `184 / 1256` · 390: `16 / 374` · 다크 · 안쪽 페이지 → 모든 섹션의 좌/우 오차 **0px**.
  - **서체 단일 체계**: 전 페이지 · 공유 입장권 · OG 70장 전부 **Pretendard 한 서체**(400~800 — 가변 woff2 1벌, 로컬 서브셋, 외부 CDN 없음). 숫자에만 `font-variant-numeric: tabular-nums`.
  - **색**: 클린 화이트 `#FFFFFF` · 쿨그레이 서피스 `#F4F5F7` · 딥 잉크 `#111318` · 헤어라인 `#E5E7EB`. 시그널은 **시네마 레드 `#DC2626`**(로고 마크·활성 탭 밑줄·무료 좌석·무료 버튼에만 절제) + **딥틸 `#0F766E`(볼 수 있음)** + **그레이 `#E9EBEF`(못 봄 ✕·취소선)**. 네온·앰버·그라데이션·이모지 아이콘 0.
  - **히어로 = 예매 배너 + 9석 미니 상영관 좌석표**: 1280×900 첫 화면에 칩과 9석 전체가, 390×844 첫 화면에 칩과 좌석표 시작이 스크롤 없이 들어온다. 모바일 좌석 제목은 `clamp(8.4px, 2.5vw, 10.2px)` 로 줄여 긴 영문 제목(`강철의 연금술사: BROTHERHOOD`)도 2줄 안에서 우측 여백 9px을 지킨다.
  - **상영시간표**: 행마다 순위 뱃지(`1위`) · 분야·점수·지난주 이동 · 제목 · **AI 6곳 합의도**(6칸 미니 바 + `5/6곳 추천`, K-드라마 상위 10편 실데이터만) · 상태 점 + 회차 버튼 `[▶ OTT · 바로 보기]` / `[상영 없음]` + `[어디서 보기]`. sticky 필터 바에 탭과 분야 칩을 단일 가로선 안에 배치.
  - **관 추가하기(1곳 더 구독)**: 후보마다 `+N편 열림` + 가로 비교 막대 + `1~5위 +M편`, 누르면 그 자리에서 추가/제거.
  - **AI 6곳 표심 히트맵**: 틸 5단계(0회는 빈칸), 열/행 클릭 → 한 줄 해설, 불일치 순 정렬. **질문 보드**: 4×2 타일(모바일 2×4), 선택 타일은 잉크 바탕, 포디엄 상위 3.
  - **내 성적표 입장권 PNG(1080×1350)**: 쿨그레이 바탕 위 흰 입장권 카드 — 짙은 헤더 → 대형 `N편 못 봄` → 9석 미니 좌석표 → 9편 상영 목록 → 절취선 · `출처: GenRank.com` · 바코드 · 고지. Pretendard 한 서체.
  - **극장 모드(다크)**: 상영관 안 어둠 `#0D0F12` · 서피스 `#12151A` · 카드 `#171A20` · 글자 `#F3F4F6`. 헤더의 `극장 모드` 토글로 전환·`localStorage` 저장.
- **OG 공유 그림(1200×630, Pillow·Pretendard 정적 TTF)**: 화이트 바탕 + 시네마 레드 띠 · 로고 마크 + 브랜드 · 왼쪽 kicker/헤드라인/서브/`출처: GenRank.com`/주소/고지 · 오른쪽 `SCREEN 01` 입장권 카드 + 바코드.
- **404 (`404.html`)**: 「404 · 상영 없는 자리」 패널 + 이번 주 1위 9편 · OTT별 링크.
- 접근성: 주요 버튼·칩·탭·링크·좌석 타깃 44×44px 이상, `:focus-visible` 2px 시네마 레드 링, 서랍 열림 중 배경 `inert` + 포커스 가둠 + Esc 닫기·포커스 복귀, `aria-pressed` · `role="dialog"` · `aria-live`, `prefers-reduced-motion` 정지, 320px까지 가로 넘침 0.
- 검수: 1440 · 1280 · 390 · 320px, 가로 넘침 0px, JS 오류 0건 (`scripts/screenshot_audit.py` → `docs/screenshots/audit-report.json`).

## 폴더 구조

```
genrank-ott/
  index.html · 404.html · robots.txt · sitemap.xml        (생성물)
  c/{key}/index.html · w/{slug}/index.html · ott/{key}/index.html · q/…   (생성물, 70쪽)
  og/*.png                                                  (생성물, 70장)
  assets/style.css · app.js · favicon.svg · fonts/
  data/
    dataset.json            빌드된 데이터(사이트·app.js 공용)
    categories.config.json  수집 카테고리 설정
    match.json              slug ↔ TMDB id
    availability.json       TMDB/JustWatch 국내 실측 (확인일 2026-12-30)
    unmatched.json          TMDB 에서 못 찾은 작품
    snapshots/2026-12-27.json · latest.json   GenRank API v2 스냅샷 (2026-12-30)
    source/genrank_2026-53.json      공개 페이지에서 확인한 2026-53 (대조용 폴백)
    source/availability.sample.json  (초기 샘플 — 이제 안 쓴다)
  scripts/
    build_dataset.py · build_fonts.py · build_site.py · screenshot_audit.py
    fetch_genrank.py · fetch_tmdb.py · test_fetch.py
  docs/screenshots/         59장 + audit-report.json
  .github/workflows/weekly_refresh.yml · deploy.yml
  .env.example · .gitignore · README.md · VIDEO_SCRIPT.md · DEMO_VIDEO_STORYBOARD.md · SUBMISSION_COPY.md
```

`data/dataset.json` 하나로 사이트를 다시 그린다.

## AI 도구와 쓴 범위 (대회 규정에 따른 공개)

| 도구 | 쓴 범위 |
|---|---|
| Claude Code (Anthropic) | 코드 작성·테스트·문구 초안 보조. 기획·기능 결정·디자인 방향·데이터 해석·최종 검수는 사람. |
| GenRank.com API v2 | 2026-53주 순위·질문·6곳 언급 수 — API v2 스냅샷(2026-12-30, 호출 29회·엔드포인트 27개). 질문별 상위 3개·브랜드 수는 공개 페이지와 대조 일치. |
| TMDB API (JustWatch) | 국내(KR) OTT 제공 정보 — 2026-12-30 실측. 44편 중 36편 확인, 8편 "확인 안 됨". |
| 글꼴 | **Pretendard 한 서체**(© 2021 Kil Hyung-jin, OFL 1.1) — 제목·본문·숫자 전부. 가변 woff2 1벌 + OG용 정적 TTF 5종(400~800) |

## 데이터 출처·고지

- 순위·점수·질문·언급 수: **출처: GenRank.com** (한국어 지수 2026-53주, 에디션 2026-12-27, 방법론 v7.3, GenRank API v2 스냅샷 2026-12-30).
- OTT 제공 정보: TMDB/JustWatch — *This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.*
- 이 서비스는 GenRank.com 과 제휴하지 않았다. 점수는 같은 카테고리·같은 주 안에서만 비교한다. "1위"는 품질·판매 순위가 아니다.
- OTT 링크는 각 OTT 의 **검색 주소**로 넘어가 해당 작품을 찾는 방식이며, 제휴·광고 링크가 아니다.

## 알려진 한계

- TMDB/JustWatch 국내 제공처 목록에 **라프텔·유튜브**가 없어 라프텔은 0편, 유튜브 무료 공개는 잡히지 않는다(무료 좌석 0편).
- TMDB에서 작품을 찾지 못한 8편(미매칭 7 + API 신규 「넷플릭스」)은 "확인 안 됨"으로 표시하고 없음으로 세지 않는다.
- 모델별 표심·질문별 상위 3개는 **K-드라마만** 실측이다. 다른 8개 카테고리는 질문별 결과를 지어내지 않는다.
- 카테고리는 GenRank 의 `TV 및 스트리밍` 9개다. 영화는 아직 넣지 않았다.
- 주간 자동 갱신(`weekly_refresh.yml`)은 데이터 파일만 커밋한다(빌드된 HTML/OG는 커밋하지 않음 — 라이브 배포에는 반영되지만 repo의 HTML은 수동 커밋이 필요하다). Actions 토큰에 `workflows` 쓰기 권한이 없어 워크플로 파일 수정은 저장소 소유자가 해야 한다.
- GenRank API 일일 한도(100회/일)를 하루에 여러 번 재실행하면 소진된다 — 소진 시 00:00 KST까지 429.

## 검증 기록

- `scripts/test_fetch.py` — 목 GenRank/TMDB 서버로 수집→빌드 파이프라인 **전부 통과** (ETag 304 재사용, 일요일 가드, 키 없음 실패, cells_4w→top3, 결과 entities→브랜드 수, matrix rows[].cells→표심, 제목 변형 재검색, rent/buy 제외, dataset 전환).
- `scripts/screenshot_audit.py` — 27개 화면·상태(1440 · 1280 · 390 · 320, 극장 모드(다크), 서랍, 빈 결과, 1~5위, 깊은 주소의 404)에서 **JS 오류 0 · 가로 넘침 0px**, 자동 검증 **62건 전부 통과**: 단일 컨테이너 정렬 실측(좌우 오차 0px) · Pretendard 한 서체만 로드 · 기본 8/0/1 → 넷플릭스 7/0/2 · 좌석 클릭 → 작품 서랍 · 필터 탭 7/2/0 · 1~5위 44편 · AI 6곳 합의도 6칸 바 · 포커스 링 2px 시네마 레드 · 입장권 캔버스 1080×1350·저장 PNG·문구 복사 · 계산기 1순위 티빙 +1 → 추가 8/0/1 → 되돌리기 · 히트맵 열/행/불일치 순 · 질문 보드 Q02 3위·Q07 1위 · 빈 결과 kicker · 다 없다 0/0/9 · 작품 페이지 「왜 1위였나」 시트 + 링크 복사 · 극장 모드 라이트↔다크 · 404 절대 링크 · 모바일 탭 타깃 44px 이상.
- `python3 scripts/build_site.py` — 70쪽 + og 70장 + sitemap 70 + robots 재생성 exit 0.
- `grep -r "grk_" .` → 키·비밀 값 0건 (예시 문자열뿐).
- 라이브(2026-12-30 07:18 KST): HTTP 200 · 상단 "샘플 OTT 정보" 배지 없음 · `출처: GenRank.com` · `TMDB/JustWatch` 고지 표시 · Playwright 캡처 `40-live-real-desktop.png` · `41-live-real-mobile.png` · `42-live-real-desktop-data.png`.
