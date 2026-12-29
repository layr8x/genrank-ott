# 1위인데, 못 봅니다

> **AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?**
> GenRank.com 한국어 지수에서 AI 6곳이 1위로 뽑은 드라마·애니·예능을, 내가 가진 OTT(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔)에서 **지금 볼 수 있는지** 가려 주고, 볼 수 있으면 **▶ 바로 보기**로 잇는 정적 웹 서비스. GenRank.com 개발·영상 공모전 2027 개발 트랙 출품작.

- 라이브: `https://layr8x.github.io/genrank-ott/` (GitHub Pages, HTTP 200 · 2026-12-30 확인)
- 스크린샷: [`docs/screenshots/`](docs/screenshots) — 390px 모바일 · 320px · 1280px 데스크톱 · 심야 상영관(다크) 모드 · 서랍 · 히트맵 · 질문 보드 · 한계가치 계산기 · 404 · 생성한 성적표 PNG(`23-share-card-netflix.png` · `23b-share-card-netflix-tving.png`)까지 51장
- 영상 트랙 대본: [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md) · 개발 트랙 시연 영상 스토리보드: [`DEMO_VIDEO_STORYBOARD.md`](DEMO_VIDEO_STORYBOARD.md) · 제출 문안(폼에 붙여넣을 작품명·요약·상세·발견 3가지·AI 도구·소셜 원고): [`SUBMISSION_COPY.md`](SUBMISSION_COPY.md)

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
| 현황판 집계 | 이번 주 1위 9편(모든 1~5위 43편) 기준 3개 숫자(볼 수 있음 / 못 봄 / 무료)와 비율 막대·한 줄 요약이 선택에 따라 즉시 다시 계산. 기본(OTT 미선택) 7·1·1 → 넷플릭스 5·1·3 → 다 없다 0·1·8 |
| **내 성적표 입장권 저장** | 미리보기 캔버스가 선택에 따라 실시간으로 다시 그려지고, **"성적표 이미지 저장"** 한 번으로 **1080×1350 PNG**(쿨그레이 바탕 + 흰 입장권: `SCREEN 01` 짙은 헤더 · 대형 `N편 못 봄` · 9석 미니 좌석표 · 9편 상영 목록 · 절취선 · 바코드 · `출처: GenRank.com` + 사이트 주소)를 내려받는다(`genrank-ott-ticket-{ott}.png`). **"성적표 문구 복사"**는 X·인스타·스레드에 붙여 넣을 같은 내용의 글(`navigator.clipboard`, 실패 시 textarea 폴백). 모바일은 `navigator.share` 파일 공유 버튼이 추가로 뜬다 |
| **OTT 1개 더 구독하면?** | 지금 고른 OTT를 기준으로 **안 쓴 OTT마다 "+N편 새로 열림"(1위 9편 기준 · 1~5위까지 +M편)**을 계산해 순위로 늘어놓는다. 줄을 누르면 그 자리에서 추가→전광판·티켓·칩이 동시에 갱신되고, 구독 중 칩의 `×`로 빼면 되돌아간다. 맨 아래 "OTT에 있는 1위 7편을 다 보려면 최소 3곳(넷플릭스·쿠팡플레이·웨이브)" |
| 상태 필터 | 전체 · 볼 수 있음 · 못 봄 · 무료 (탭마다 개수) |
| 분야 필터 | 전체 · 한국드라마 · 해외시리즈 · 애니 · 예능·다큐 |
| 범위 전환 | **1위만 9편** ↔ **1~5위까지 43편** |
| 이번 주 발견 | "9편 중 2편은 국내 OTT 어디에도 없습니다 — 「핑계고」는 유튜브, 「언내추럴」은 어디에도" |
| ▶ 바로 보기 | 해당 OTT 검색 주소로 새 창 이동(넷플릭스·티빙·쿠팡플레이·웨이브·디즈니+·왓챠·라프텔·유튜브) |
| 어디서 보기(서랍) | 판정, OTT별 제공(구독 포함·무료·시청 메모), 6곳 표심, 시즌·화수 메모, GenRank 원문 링크, 샘플 안내 |
| **AI 6곳 표심 히트맵** | K-드라마 상위 10개 × AI 6곳 언급 수를 틸 단색 5단계(0회는 빈칸)로. **열 머리를 누르면** 그 AI의 표심(합계·10편 모두 언급 여부·가장 많이 부른 작품·종합 1위는 몇 회), **작품 이름을 누르면** 그 작품의 6곳 표심(언급한 곳·최다/최소 모델·0회 모델)이 한 줄로 열린다. **"불일치 순"** 정렬은 0회가 많은 작품(비밀의 숲 등)을 위로 |
| **질문별 1위 역전 보드** | 질문 8개 타일(Q01~Q08)에 그 질문의 1위 이름이 8개 다 다르게 박혀 있고, 타일을 누르면(←/→ 키도) 상위 3위 포디엄과 "종합 1위 「갯마을 차차차」는 이 질문에서 3위 / Q07에선 1위"가 열린다. 8개 패널 전부 첫 HTML에 들어 있다(JS는 전환만) |
| 빈 결과 처리 | 예: 디즈니+에는 1위 도합 0편 → 안내 + "1~5위 2편 보기" 대안 목록 |
| 극장 모드(다크) | 헤더의 `극장 모드` 토글 — 기본은 화이트 예매 앱, 켜면 상영관 안 어둠(`#0D0F12`), `localStorage` 저장 |
| 작품 페이지 에디토리얼 시트 | 「왜 1위였나」 — 순위·점수 / 지난주 대비 / 질문 합산 실제 값 + 작품 링크 복사 · X 공유 버튼 |
| 페이지별 SEO | 69개 주소: 홈, 카테고리 9, 작품 43, OTT 7, 질문 9 · 페이지마다 title·description·og:image(1200×630 PNG)·canonical·JSON-LD |
| 출처 표기 | 모든 페이지 푸터에 **출처: GenRank.com** (눈에 보이는 텍스트) + 측정 주 + 원문 링크 · 입장권 PNG에도 `출처: GenRank.com`과 사이트 주소 |

### 데이터 상태 (정직하게)

| 데이터 | 지금 상태 | 출처 |
|---|---|---|
| 순위·점수·질문·6곳 언급 수 | **실측** (2026-53주, 에디션 2026-12-27, 방법론 v7.3) | GenRank.com 공개 한국어 페이지에서 2026-12-30 직접 확인 |
| OTT 제공 정보 | **샘플(가상)** — 화면 곳곳에 상단 공지 바(#F4F5F7)로 표시 | TMDB 키 연결 후 `scripts/fetch_tmdb.py` 가 실측으로 교체 |

- 상단 공지 바: "샘플 OTT 정보 — GenRank 순위·질문·표심은 2026-53주 공개 페이지 실측 · OTT 제공 정보(어디서 보나)는 아직 샘플(가상)이며 TMDB 키 연결 후 실측으로 바뀝니다."
- 서랍·작품 페이지에도 "샘플 모드" 문구와 확인일(2026-12-29)이 붙는다. **실측이 아닌 값을 실측인 척하지 않는다.**
- AI 6곳 표심(모델별 언급 수)과 질문별 상위 3개는 지금 **K-드라마만** 공개 페이지에서 확인했다. 다른 8개 카테고리는 키 발급 후 API로 채운다(템플릿은 준비되어 있고, 없는 데이터는 지어내지 않는다).
- "1위"는 품질·판매 순위가 아니라 "AI 6곳이 그 카테고리 질문들에서 가장 자주·앞서 언급한 작품"이다. 점수는 상한이 없어 같은 카테고리·같은 주 안에서만 비교한다.

### 이번 주(2026-53) 찾은 사실 — 화면에 박은 수치

- AI 6곳이 1위로 뽑은 **9편 중 2편**은 국내 OTT 어디에도 없다: 「핑계고」(유튜브 무료 공개 — 9개 카테고리 1위 중 유일한 OTT 밖 작품), 「언내추럴」.
- **넷플릭스 하나로 9편 중 5편**. 한 곳에서만 볼 수 있는 1위 5편 — 어느 OTT를 쓰느냐에 따라 만나는 1위가 달라진다.
- **이번 주 1위가 바뀐 카테고리**: K-드라마 — 오징어 게임(지난주 1위) → 갯마을 차차차.
- **K-드라마 질문 8개에서 1위는 8번 모두 달랐다.** 종합 1위 「갯마을 차차차」가 1위인 질문은 "힐링되는 드라마 추천해 줘" 하나뿐 — "설레는 로코"에선 3위, 여섯 질문에선 상위 3개에도 없다. 오히려 "역대 최고"는 모래시계, "글로벌"은 오징어 게임이 1위다.
- **OTT 1개 더 구독하면?** 넷플릭스만 쓰면 1위 5편·무료 1편을 보고 3편을 못 본다. 다음 한 곳은 **웨이브(+1 「프렌즈」)** 또는 **쿠팡플레이(+1 「런닝맨」)**. OTT에 있는 1위 7편을 모두 보려면 최소 **3곳(넷플릭스·쿠팡플레이·웨이브)** — 나머지 2편(핑계고·언내추럴)은 국내 OTT에 없다.
- K-드라마 상위 10개 표심: 「갯마을 차차차」는 6곳 중 5곳이 언급(네이버 AI탭 0회), 「시그널」은 Gemini만 11회로 가장 많이 불렀다. Gemini는 이 10편에서 합쳐 64회 · 10편 모두에서 언급. 「비밀의 숲」은 Gemini 10회·네이버 AI탭 0회로 불일치가 가장 크다.

## 실행해 보기

정적 사이트라 빌드 도구가 없어도 된다. Node.js 없이 Python 3.12만 쓴다.

```bash
cd contests/genrank-ott
python3 -m http.server 8000      # http://localhost:8000
```

다시 빌드:

```bash
python3 scripts/build_dataset.py   # data/source → data/dataset.json
python3 scripts/build_fonts.py     # 글자 서브셋 → assets/fonts/*.woff2 + OG용 TTF
python3 scripts/build_site.py      # dataset.json → HTML 69쪽 + og/*.png + sitemap.xml + robots.txt
python3 scripts/screenshot_audit.py   # Playwright: 390/320/1280·다크 검수 + 스크린샷 + 오버플로 검사
python3 scripts/test_fetch.py      # 실측 수집 스크립트 목 서버 테스트 (네트워크·키 불요)
python3 scripts/fetch_genrank.py --selftest
python3 scripts/fetch_tmdb.py --selftest
```

의존성: `pillow`(og 이미지), `playwright`(검수 선택). 사이트 자체는 의존성 0.

## 실측으로 전환하기 (키를 받으면)

1. **GenRank API 키** — https://www.genrank.com/api-key (Google 로그인 → 개발 트랙 참가 등록 + 문자 인증 → 키 `grk_…` 는 한 번만 표시). 한도 30회/분 · 1,000회/일 · 10,000회/월(2027-01-19까지), **일요일 KST엔 10회/분 · 100회/일**.
2. **TMDB API 키** — https://www.themoviedb.org/settings/api (무료).
3. `.env.example` → `.env` 에 두 키를 넣거나 셸 환경변수로 준다. `.env` 는 커밋하지 않는다(`.gitignore`).
4. 실행:

```bash
export GENRANK_API_KEY=grk_...
export TMDB_API_KEY=...
python3 scripts/fetch_genrank.py --discover "드라마"   # §0.4 검증: 콘텐츠 카테고리 key 확인
python3 scripts/fetch_genrank.py                      # data/snapshots/{week_start}.json + latest.json
python3 scripts/fetch_tmdb.py                         # data/availability.json (KR), match.json 의 tmdb_id 채움
python3 scripts/build_dataset.py && python3 scripts/build_site.py
```

- `fetch_genrank.py` 는 **일요일 KST 에는 실행을 거부**한다(측정일·저한도). 필요하면 `--force`.
- `build_dataset.py` 는 `data/snapshots/latest.json`(API 스냅샷) → `data/availability.json`(TMDB) → 없으면 `data/source/*` 순으로 읽는다. 파일만 있으면 자동 전환되고 상단 안내 띠·푸터 문구도 "실측"으로 바뀐다.
- `fetch_tmdb.py` 는 `match.json` 에 tmdb_id 가 없으면 `/search` 를 불러 제목+연도가 강하게 일치하는 것만 채운다. 첫 실측 후 `data/unmatched.json` 과 `match.json` 을 한 번 눈으로 검수한다.
- rent/buy(대여·구매)는 이 서비스의 질문("내 구독 OTT에 있나")과 달라 offers 에 넣지 않는다. 필요하면 `fetch_tmdb.py` 의 `KIND_KEEP` 에 추가.

## 배포

### GitHub Pages (권장)

1. 공개 저장소 `layr8x/genrank-ott` 를 만들고 이 폴더를 푸시한다. (사용자 승인 후에만!)
2. 저장소 Settings → **Pages → Build and deployment → Source: GitHub Actions**.
3. Secrets 에 `GENRANK_API_KEY`, `TMDB_API_KEY` 를 넣는다.
4. `scripts/build_site.py` 의 `PUBLIC_ORIGIN` 을 실제 주소로 맞춘다(지금은 `https://layr8x.github.io/genrank-ott`). 내부 링크는 전부 상대 경로라 폴더를 그대로 올려도 동작한다.
5. Actions 탭에서 `Weekly refresh · Monday 06:00 KST` → Run workflow 로 1회 수동 실행.

### Vercel (대안)

- New Project → 이 폴더를 import, Framework Preset **Other**, Build Command 비움, Output Directory `.` — 그대로 정적 배포된다.
- 주간 갱신은 GitHub Actions 가 커밋한 결과를 Vercel 이 자동으로 다시 배포한다(또는 Vercel Cron → API Route 없이 GitHub Actions 만 쓰고 `PUBLIC_ORIGIN` 을 Vercel 도메인으로).

### 주간 자동 갱신 — `.github/workflows/weekly_refresh.yml`

- `cron: "0 21 * * 0"` = **UTC 일요일 21:00 = KST 월요일 06:00**. 일요일 KST 수집을 피한다(한도 10/분·100/일).
- 흐름: `fetch_genrank.py` → `fetch_tmdb.py` → `build_dataset.py` → `build_site.py` → 데이터 커밋 → Pages 배포. 수집이 실패해도 이전 스냅샷으로 빌드·배포하고, 작업은 실패로 끝나 GitHub 알림이 간다.
- API 호출: 주 1회 약 30~40콜(질문별 결과는 설정한 카테고리·질문 수만큼 차감) → 월 200콜 미만. ETag(`If-None-Match`)로 304 면 본문을 다시 받지 않는다.
- 브라우저에서는 GenRank/TMDB 를 **호출하지 않는다**(키 노출 0, CORS 없음). 수집은 빌드 시점에만.

## 쓴 GenRank.com API 경로 (v2, 전부 GET · `language=ko`)

| 경로 | 쓰임 | 결과를 어디에 |
|---|---|---|
| `GET /runs?language=ko&weeks=2` | 새 주가 `completed` 인지 확인 | `meta.week_start` |
| `GET /models?language=ko&scope=national` | 측정 패널 6곳 이름·가중치 | `meta.panel` |
| `GET /categories/{key}/rankings?language=ko&limit=10` | 카테고리 순위(1~5위 저장) | `categories[].rankings`, 카테고리·작품·OTT 페이지 |
| `GET /categories/{key}/questions?language=ko&limit=30` | 질문 목록·질문 랭킹 점수 | `categories[].questions[]`, `/q/` 페이지 |
| `GET /questions/{slug}/results?language=ko` | 6곳 응답에서 질문별 상위 3개 집계 | `questions[].top3` |
| `GET /categories/{key}/matrix?language=ko&limit=10` | 표면(모델)별 언급 수 | `categories[].model_mentions` (6곳 표심 표) |
| `GET /categories?language=ko&q=드라마` | `--discover` 모드: 카테고리 key 확인 | 터미널 출력 |

- 키 발급 직후 `--discover` 로 키·카테고리 명을 확인하고 `data/categories.config.json` 을 확정한다. 지금 카테고리 key 9개는 공개 페이지에서 확인한 실제 값이다: `content-tv-kdramas`, `content-tv-drama`, `content-tv-comedy`, `content-tv-jdramas`, `content-tv-anime`, `content-tv-reality`, `content-tv-talk`, `content-tv-docseries`, `content-tv-variety`.
- 원문 링크: 카테고리 `https://www.genrank.com/ko-kr/c/{key}`, 엔티티 `https://www.genrank.com/ko-kr/e/{slug}` (실제 slug, 예: `갯마을-차차차`, `breaking-bad-2`).

## 페이지·주소

| 주소 | 수 | 내용 |
|---|---|---|
| `/` | 1 | 히어로 · OTT 칩 · 전광판 · 내 성적표 저장(캔버스 미리보기·PNG·문구 복사) · 이번 주 발견 · OTT 1개 더 구독하면?(한계가치 계산기) · 필터 · 티켓 목록 · 6곳 표심 히트맵 · 질문별 1위 역전 보드 · 데이터 안내 |
| `/c/{key}/` | 9 | 카테고리 1~5위, 질문별 1위(K-드라마), 6곳 표심 표 |
| `/w/{slug}/` | 43 | 작품 상세: 판정 · OTT별 보기 · 표심 · 출처 |
| `/ott/{ott}/` | 7 | OTT별 "볼 수 있는 1위 / 없는 1위 / 2~5위" |
| `/q/content-tv-kdramas/` · `/q/content-tv-kdramas-{1..8}/` | 9 | 질문 8개 목록과 질문별 상위 3개 |
| `sitemap.xml`, `robots.txt`(Allow + Sitemap), `404.html` | | |
| `og/*.png` | 69 | 1200×630 공유 그림 (페이지마다 문구 다름) |

- 첫 HTML 에 본문이 전부 들어 있다(SSG). JS 는 필터·서랍·테마만 한다. JS 없이도 1위 9편·OTT별 페이지가 보인다.
- `robots.txt` 는 `Allow: /` 이고 `noindex` 없음.

## 디자인

- **컨셉: 리얼 멀티플렉스 예매 보드 — CGV·메가박스 상영관/회차/좌석 UI.**
  - **단일 가로폭(Container Alignment)**: 상단 공지 바 · 헤더 · 히어로 · 상영시간표 · 관 추가 · 성적표 · 6곳 표심 · 데이터 · 푸터 · 안쪽 페이지 전부가 하나의 컨테이너 `--wrap: 1120px`(`padding-inline: 24px`, 모바일 `16px`) 안에서 좌/우 엣지가 1px도 어긋나지 않는다. Playwright 실측 — 1280: `104 / 1176` · 1440: `184 / 1256` · 390: `16 / 374` · 다크 · 안쪽 페이지 → 모든 섹션(공지·헤더·히어로·발견·상영표 머리/필터바/목록·관 추가·성적표·히트맵·데이터·푸터·카드 블록)의 좌/우 오차 **0px**.
  - **서체 단일 체계**: 전 페이지 · 공유 입장권 · OG 69장 전부 **Pretendard 한 서체**(Regular 400 / Medium 500 / SemiBold 600 / Bold 700 / ExtraBold 800 — 가변 woff2 1벌, 로컬 서브셋, 외부 CDN 없음). 순위·시간·좌석 수·퍼센트에만 `font-variant-numeric: tabular-nums`. 세리프·모노 없음.
  - **색**: 클린 화이트 `#FFFFFF` · 쿨그레이 서피스 `#F4F5F7` · 딥 잉크 `#111318` · 서브 `#555B66`/`#5F6773` · 헤어라인 `#E5E7EB`. 시그널은 **시네마 레드 `#DC2626`**(로고 마크·활성 탭 밑줄·무료 좌석·무료 버튼에만 절제) + **딥틸 `#0F766E`(볼 수 있음)** + **그레이 `#E9EBEF`(못 봄 ✕·취소선)** 세 가지. 네온·앰버·그라데이션·이모지 아이콘 0.
  - **히어로 = 예매 배너 + 9석 미니 상영관 좌석표**: 왼쪽 제목(`AI 6곳이 1위로 뽑은 9편, [내 OTT]에서 지금 볼 수 있나?`)·덱·OTT 선택 칩(극장 지점 탭 느낌), 오른쪽 `SCREEN 01` 패널 — 스크린 곡선 아래 3×3 좌석 9개(각 좌석 = 이번 주 1위 1편, A1~C3, 분야 태그 + 제목). OTT를 누르면 좌석 색이 실시간으로 바뀌고(틸=볼 수 있음 / 레드=무료 / 그레이 ✕=못 봄), 좌석을 누르면 그 작품 상세 서랍이 열린다. 아래 3숫자(볼 수 있음/못 봄/무료) + 비율 막대 + 한 줄 요약. 1280×900 첫 화면에 칩과 9석 전체가, 390×844 첫 화면에 칩과 좌석표 시작이 스크롤 없이 들어온다.
  - **상영시간표**: 행마다 순위 뱃지(`1위`) · 분야·점수·지난주 이동 · 제목 · 연도/회차 · **AI 6곳 합의도**(6칸 미니 바 + `5/6곳 추천`, K-드라마 상위 10편 실데이터만) · 오른쪽 상태 점(틸/레드/그레이) + 회차 버튼 `[▶ 넷플릭스 · 바로 보기]` / `[▶ 유튜브 · 바로 보기(레드)]` / `[상영 없음]` + `[어디서 보기]`. sticky 필터 바에 탭(전체·볼 수 있음·못 봄·무료, 개수 포함)과 분야 칩을 단일 가로선 안에 배치.
  - **관 추가하기(1곳 더 구독)**: 후보마다 `+N편 열림` + 가로 비교 막대 + `1~5위 +M편`, 누르면 그 자리에서 추가/제거.
  - **AI 6곳 표심 히트맵**: 틸 5단계(0회는 빈칸, 0회 칸 테두리), 열/행 클릭 → 한 줄 해설, 불일치 순 정렬. **질문 보드**: 4×2 타일(모바일 2×4), 선택 타일은 잉크 바탕, 포디엄 상위 3.
  - **내 성적표 입장권 PNG(1080×1350)**: 쿨그레이 바탕 위 흰 입장권 카드 — 짙은 헤더(`SCREEN 01` 알약 · 2026-53주 · 브랜드 · `내 OTT: 넷플릭스` · 볼 수 있음/무료/못 봄 요약) → 대형 `N편 못 봄` → 9석 미니 좌석표(3×3, 범례) → 9편 상영 목록(좌석 번호 순, 상태·위치) → 절취선 · `출처: GenRank.com` · 사이트 주소 · 바코드 · 고지. Pretendard 한 서체, 로컬 woff2 로딩을 기다렸다 그린다.
  - **극장 모드(다크)**: 상영관 안 어둠 `#0D0F12` · 서피스 `#12151A` · 카드 `#171A20` · 글자 `#F3F4F6`, 시그널은 `#F87171`/`#2DD4BF`로 밝게. 헤더의 `극장 모드` 토글로 전환·`localStorage` 저장.
- **OG 공유 그림(1200×630, Pillow·Pretendard 정적 TTF)**: 화이트 바탕 + 맨 위 시네마 레드 띠 · 로고 마크 + 브랜드 · 왼쪽 kicker 알약 / 800 헤드라인 / 서브 / `출처: GenRank.com` / 주소 / 고지 · 오른쪽 `SCREEN 01` 입장권 카드(홈·OTT은 3×3 좌석 색 + `7/9` 같은 큰 숫자 + `지금 볼 수 있음 · 무료 1 · 못 봄 1`, 카테고리/작품/질문은 큰 `1위`/`Q2` + 라벨) + 바코드. 줄바꿈은 `「」〈〉()` 안을 한 덩어리로 묶는 최소 제곱 배분, 64px부터 줄여 두 줄 안에 넣는다. 작품 제목 꼬리의 괄호 설명(`진격의 거인 (애니메이션)`)은 OG 에서만 뺀다.
- **404 (`404.html`)**: 「404 · 상영 없는 자리」 패널 + 이번 주 1위 9편 · OTT별 링크. GitHub Pages 가 어느 깊이의 주소에서도 그대로 보여 주므로 자산·링크를 배포 원본의 절대 주소(`PUBLIC_ORIGIN`)로 박는다.
- 접근성: 주요 버튼·칩·탭·링크·좌석 타깃 44×44px 이상(320/390에서 자동 검사, 히트맵 열 머리만 예외), `:focus-visible` 2px 시네마 레드 링(`#DC2626`), 서랍 열림 중 배경 `inert` + 포커스 가둠 + Esc 닫기·열었던 버튼(좌석 포함)으로 포커스 복귀, `aria-pressed` · `role="dialog"` · `aria-live`(칩·필터 변경은 `#srStatus` 한 줄, 히트맵 `#heatDetail`, 계산기 `#addOneStatus`, 성적표 `#shareStatus`, 링크 복사 `#copyStatus`), `prefers-reduced-motion` 시 전환·애니메이션 전부 정지, 320px까지 가로 넘침 0. 본문 대비는 WCAG AA(4.5:1) 이상(서피스 위 보조 회색 `#5F6773` 5.24:1 · 레드 텍스트 `#C81E1E` 5.26:1).
- 검수: 1440 · 1280 · 390 · 320px, 가로 넘침 0px, JS 오류 0건 (`scripts/screenshot_audit.py` → `docs/screenshots/audit-report.json`).

## 폴더 구조

```
genrank-ott/
  index.html · 404.html · robots.txt · sitemap.xml        (생성물)
  c/{key}/index.html · w/{slug}/index.html · ott/{key}/index.html · q/…   (생성물, 69쪽)
  og/*.png                                                  (생성물, 69장)
  assets/style.css · app.js · favicon.svg · fonts/
  data/
    dataset.json            빌드된 데이터(사이트·app.js 공용)
    categories.config.json  수집 카테고리 설정
    match.json              slug ↔ TMDB id
    source/genrank_2026-53.json      공개 페이지에서 확인한 실측 2026-53
    source/availability.sample.json  OTT 제공 정보 샘플
    snapshots/              API 스냅샷 저장 위치
  scripts/
    build_dataset.py · build_fonts.py · build_site.py · screenshot_audit.py
    fetch_genrank.py · fetch_tmdb.py · test_fetch.py
  docs/screenshots/         53장 + audit-report.json
  .github/workflows/weekly_refresh.yml
  .env.example · .gitignore · README.md · VIDEO_SCRIPT.md · DEMO_VIDEO_STORYBOARD.md · SUBMISSION_COPY.md
```

`data/dataset.json` 하나로 사이트를 다시 그린다. 손으로 고칠 곳은 `data/source/*`(샘플/실측 원천)과 `data/categories.config.json` 뿐이다.

## AI 도구와 쓴 범위 (대회 규정에 따른 공개)

| 도구 | 쓴 범위 |
|---|---|
| Claude Code (Anthropic) | 코드 작성·테스트·문구 초안 보조. 기획·기능 결정·디자인 방향·데이터 해석·최종 검수는 사람. |
| GenRank.com 공개 페이지 | 2026-53주 순위·질문·6곳 언급 수 확인(2026-12-30). API 키 연결 후 API 로 교체. |
| TMDB API (JustWatch) | 국내 OTT 제공 정보 — 키 연결 후 사용. 지금은 샘플. |
| 글꼴 | **Pretendard 한 서체**(© 2021 Kil Hyung-jin, OFL 1.1) — 제목·본문·숫자 전부. 사이트에 쓰인 글자만 추려 가변 woff2 1벌(`pretendard-var.woff2`)로 동봉(외부 CDN 없음, 라이선스 전문 `assets/fonts/LICENSES.md`), OG용 정적 TTF 5종(400/500/600/700/800) |

## 데이터 출처·고지

- 순위·점수·질문·언급 수: **출처: GenRank.com** (한국어 지수 2026-53주, 에디션 2026-12-27, 방법론 v7.3, 2026-12-30 확인 또는 API v2 스냅샷).
- OTT 제공 정보: TMDB/JustWatch — *This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.*
- 이 서비스는 GenRank.com 과 제휴하지 않았다. 점수는 같은 카테고리·같은 주 안에서만 비교한다. "1위"는 품질·판매 순위가 아니다.
- OTT 링크는 각 OTT 의 **검색 주소**로 넘어가 해당 작품을 찾는 방식이며, 제휴·광고 링크가 아니다.

## 알려진 한계

- OTT 제공 정보가 아직 **샘플(가상)** 이다. TMDB 키 없이 만든 값이라 실제 제공처와 다를 수 있다. 상단 공지 바·서랍·푸터에 항상 표시된다.
- 모델별 표심·질문별 상위 3개는 **K-드라마만** 실측이다(공개 페이지에서 확인 가능한 범위). 나머지는 키 발급 후 `/questions/{slug}/results`·`/categories/{key}/matrix` 로 자동으로 채워진다.
- 카테고리는 GenRank 의 `TV 및 스트리밍` 9개다. 영화(`영화 및 시네마` 하위)는 아직 넣지 않았다 — `categories.config.json` 에 key 만 추가하면 같은 화면으로 붙는다.
- 주간 자동 갱신 배포(`.github/workflows/weekly_refresh.yml`, 매주 월 06:00 KST)와 Pages 배포(`deploy.yml`)는 실행 중이다. 스크립트 자체는 목 서버 테스트(`test_fetch.py`)로도 검증했다.

## 검증 기록

- `scripts/test_fetch.py` — 목 GenRank/TMDB 서버로 수집→빌드 파이프라인 30여 항목 **전부 통과** (ETag 304 재사용, 일요일 가드, 키 없음 실패, matrix→표심, top3 집계, TMDB provider 이름 매핑, rent/buy 제외, dataset 전환).
- `scripts/screenshot_audit.py` — 27개 화면·상태(1440 · 1280 · 390 · 320, 극장 모드(다크), 서랍, 빈 결과, 1~5위, 깊은 주소의 404)에서 **JS 오류 0 · 가로 넘침 0px**, 자동 검증 **62건 전부 통과**: **단일 컨테이너 정렬 실측(1280→104/1176 · 1440→184/1256 · 390→16/374 · 다크 · 안쪽 페이지 → 좌우 오차 0px, ≤1 기준)** · Pretendard 한 서체만 로드 · 기본 7/1/1 → 넷플릭스 5/1/3(좌석 9개 색·현황판·비율 막대·제목 일괄 갱신) · 좌석 클릭 → 작품 서랍 · 필터 탭 5/3/1 · 1~5위 43편 · AI 6곳 합의도 6칸 바 · 포커스 링 2px 시네마 레드 · 입장권 캔버스 1080×1350·저장 PNG 1080×1350(`genrank-ott-ticket-netflix.png`)·문구 복사 · 계산기 1순위 웨이브 +1 → 추가 6/1/2 → 되돌리기 · 히트맵 열/행/불일치 순 · 질문 보드 Q02 3위·Q07 1위 · 카테고리 페이지 · 빈 결과 kicker/대안 제목 · 다 없다 0/1/8 · 작품 페이지 「왜 1위였나」 시트 + 링크 복사 · 극장 모드 라이트↔다크 · 404 절대 링크 · 모바일 탭 타깃 44px 이상. 스크린샷 53장 저장(`30-desktop-dark-hero.png` · `23b-share-ticket-netflix-tving.png` · `33-desktop-404.png` 포함).
- `python3 scripts/build_fonts.py` — 사이트 글자만 추린 Pretendard 가변 woff2 1종 + OG용 정적 TTF 5종(400~800) 생성 exit 0.
- `python3 scripts/build_site.py` — 69쪽 + og 69장 + sitemap + robots 재생성 exit 0.
- `grep -r "grk_" .` → 키·비밀 값 0건 (`.env.example`·docstring 의 예시 문자열뿐).
