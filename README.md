# 라이트노벨 대시보드

작품별 탭으로 플랫폼마다 독자 반응(조회·계속 읽는 독자·평가·댓글)을 숫자와 추세로 보고, 작가가 집필 방향을 정하는 데 쓰는 관리판.

- 화면: `index.html` (단일 파일, `data/data.js`를 읽음 — 로컬 파일로 열어도, GitHub Pages로 열어도 됨)
- 담당: 작품5 연재 운영 탭(작가 역할). 수치 수집은 자동, 해석·방향은 작가가 매일 갱신.

## 매일 흐름

1. 작업 스케줄러 `NovelDashboard_Daily` (매일 09:00, PC가 꺼져 있었으면 켜진 뒤 실행)가 `collect/collect.ps1` 실행
2. Aside로 플랫폼 페이지를 **읽기만** 해서 원문을 `data/raw/<날짜>.jsonl`에 저장 (다른 Aside 작업과 `Local\InstaQueuePost` 뮤텍스 공유)
3. `collect/build.py`가 숫자를 뽑아 `data/metrics.csv`, `data/episodes.csv`에 쌓고 `data/data.js` 생성
4. 커밋(원격이 있으면 푸시). 로그: `collect/collect_log.txt`

수동 실행: `powershell -ExecutionPolicy Bypass -File G:\works\lightnovel-dashboard\collect\collect.ps1`

## 작가가 갱신하는 파일

| 파일 | 내용 |
|---|---|
| `data/notes.json` | 작품별 요약(현재 수치는 직접 쓰지 말고 `{narou.views}`, `{munpia.ep1}`처럼 적으면 최신 수집값이 채워진다), 집필 방향(우선순위·근거·상태), 할 일 |
| `data/feedback.json` | 독자 반응 기록: 댓글 원문 요지 또는 수치 신호 → 작가 해석 → 반영 계획 → 상태 |
| `data/works.json` | 작품·플랫폼 목록 (새 작품/플랫폼 추가 시) |

고친 뒤 `python -X utf8 collect/build.py`로 `data.js`를 다시 만든다.

## 새 플랫폼·작품 추가

1. `collect/targets.json`에 `{key: "<작품>.<플랫폼>", url, from, max}` 추가 (한 묶음은 Aside 120초 제한 안에서 4~6페이지)
2. `collect/build.py`의 `parse()`에 그 플랫폼 정규식 추가
3. `data/works.json`에 플랫폼 추가

## 지표 정의

- 도달: 조회·읽기·PV (나로우는 KASASAGI 누적 PV)
- 계속 읽는 독자: 선호·팔로워·북마크·책장·관심
- 평가: 추천·별점 수·★·투표·평가 pt
- 잔존: 회차별 조회에서 2화÷1화, 10화÷1화 (문피아·노벨피아처럼 회차별 조회가 보이는 곳만)
- (추정): 플랫폼 화면에 이름표 없이 숫자만 보이는 항목(조아라 2·4번째 숫자, 에브리스타 두 숫자)
- 2026-12-04~09 작품5 수치는 대화 중 확인한 값을 손으로 넣은 것(`source=manual`)
