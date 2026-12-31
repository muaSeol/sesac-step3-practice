# Step3 실습 저장소

숙명여대 SeSAC AI 과정 Step3(16일차부터)의 실습 저장소입니다. 수업 날 아침에 그날 일차 폴더가 하나씩 더해집니다.

## 수록 자료

| 일차 | 폴더 | 배우는 것 |
|---|---|---|
| 16일차 | `day16_FastAPI_Layered` | FastAPI 기초(엔드포인트, 경로 매개변수와 쿼리 스트링, SQLite 조회와 저장, 스키마와 422, 의존성과 lifespan). `routers/` 로 나눈 쇼핑몰 API(페이지네이션, 상품 사진). Layered 아키텍처로 나눈 쇼핑몰 서비스(API, 서비스, 에이전트, 데이터 접근 계층): 회원 가입과 로그인 토큰, 관리자 권한, 주문과 재고 트랜잭션, 상담 에이전트, 따로 실행하는 Streamlit 화면 |
| 17일차 | `day17_LangGraph_SSE` | 온라인 서점의 상담으로 Mock 모델과 그래프 테스트, 비동기, SSE, SSE 를 받는 Streamlit 화면 익히기. 16일차 쇼핑몰의 상담을 LangGraph 상담 그래프로 바꾸고, 진행 상황과 답을 실시간으로 보내기 |
| 18일차 | `day18_CI` | 온라인 서점의 코드로 린트(ruff), 타입 검사(mypy), 테스트(pytest) 익히기. 쇼핑몰 서비스에 테스트를 붙이고, PR 마다 GitHub Actions 로 세 검사를 실행해 통과한 코드만 main 에 병합하기. 프리 커밋으로 commit 하기 직전에 린트와 포맷 실행하기 |
| 19일차 | `day19_Docker_CD` | Docker 와 Compose 기초. 쇼핑몰 서비스를 이미지로 만들어 구글 클라우드의 VM 에서 nginx, 앱, PostgreSQL 세 컨테이너로 실행하기. main 에 병합하면 GitHub Actions 가 검사하고, 이미지를 GHCR 에 올려 VM 에 자동으로 배포하기. Next.js 화면을 Vercel 에 배포해 연결하기 |
| 20일차 | `day20_Observability` | 온라인 서점의 상담을 Langfuse 에 기록해 느린 구간을 찾고, 모델 호출을 LLM 게이트웨이(LiteLLM)로 보내기. 배포한 쇼핑몰의 상담을 기록하고, 배송 조회를 더해 느린 원인과 비용 찾기 |

## 꼭 지킬 것

> 받은 일차 폴더는 고치지 않습니다. 실습은 `내작업/` 폴더 안의 일차 폴더에서 합니다.

`내작업/`은 git 에 올라가지 않으므로 새 자료를 받아도 내 작업이 지워지지 않습니다. 원본을 고치면 새 자료를 받을 때 막힙니다.

## 시작하기

① 저장소를 받고 환경을 만듭니다. 패키지는 저장소 맨 위 `.venv` 하나에 설치합니다.

```bash
cd ~/sesac
git clone https://github.com/muaSeol/sesac-step3-practice.git
cd sesac-step3-practice
uv sync
```

② 저장소 맨 위에 `.env`를 만듭니다. Step2 실습 저장소의 `.env`를 복사하면 아래 표의 위 세 줄이 들어 있습니다. 나머지는 20일차에 더합니다.

```bash
cp ../sesac-step2-practice/.env .env
```

| 키 | 쓰는 곳 |
|---|---|
| `UPSTAGE_API_KEY` | Solar |
| `TIMELY_API_KEY` | Jev |
| `SUPABASE_DB_URL` | Supabase 공고 테이블, 문서 검색 |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL` | 20일차부터. Langfuse 에 기록 보내기 |
| `LITELLM_MASTER_KEY` | 20일차. 내 컴퓨터에서 켠 LLM 게이트웨이의 키 |
| `PYTHONUTF8` | 20일차. Windows 에서 게이트웨이가 한글 설정 파일을 읽게 하는 값 `1` |

③ 업데이트 도우미를 실행합니다. `내작업/` 폴더를 만들고 일차 폴더를 복사합니다. `.env`는 복사하지 않습니다. 서비스는 위로 올라가 저장소 맨 위 `.env`를 읽으므로 키는 맨 위 `.env` 하나에만 적습니다.

```bash
uv run 업데이트.py
```

④ `내작업/` 안의 실습할 폴더로 옮겨 실행합니다. 16일차는 `day16_FastAPI_Layered` 안의 `day16_01_fastapi_basics`부터, 17일차는 `day17_LangGraph_SSE` 안의 `day17_01_graph_async_sse`부터, 18일차는 `day18_CI` 안의 `day18_01_code_checks`부터, 20일차는 `day20_Observability` 안의 `day20_01_bookstore`부터 합니다. 실습 폴더에는 `pyproject.toml`과 `.venv`가 없습니다(새 저장소로 복사해 쓰는 19일차 실습 01은 예외). 실습 폴더에서 `uv run`을 실행하면 위로 올라가 맨 위 환경을 씁니다.

```bash
cd 내작업/day16_FastAPI_Layered/day16_01_fastapi_basics
uv run uvicorn 01_first_app:app
```

`day16_02_shop_routers`는 `uv run uvicorn main:app`으로 켜고, `day16_03_layered_service`는 `app/` 폴더 안에 앱이 있으므로 `uv run uvicorn app.main:app`으로 켭니다. 17일차부터의 명령은 실습 폴더의 `README.md`에 있습니다. 19일차 실습 01과 02는 새 저장소 `shop-backend`와 `shop-front`에서 합니다. 19일차 과제는 18일차의 `idol-chatbot`에서 이어서 하고, 화면은 새 저장소 `idol-front`로 만듭니다. 20일차 실습 02는 `shop-backend`에서, 과제는 `idol-chatbot`에서 이어서 합니다.

- VS Code 로 저장소 폴더를 열고, Python 인터프리터로 맨 위 `.venv`를 고릅니다.

## 새 자료 받기

새 일차가 올라왔다는 안내를 받으면 저장소 폴더에서 다시 실행합니다.

```bash
uv run 업데이트.py
```

| 순서 | 하는 일 |
|---|---|
| 1 | 서버의 새 자료를 받습니다(git pull). 원본을 고쳐 받기가 막히면 고친 파일을 `.백업/`에 보관하고 원본으로 되돌립니다 |
| 2 | `uv sync`로 맨 위 파이썬 환경을 새 자료에 맞춥니다 |
| 3 | `내작업/`에 없는 일차 폴더를 복사합니다. 이미 있는 일차 폴더는 건드리지 않습니다 |

새 일차 폴더에는 그날 실습의 시작 코드가 들어 있습니다. 전날 내가 짠 코드는 전날 폴더에 그대로 남습니다.

## 내작업을 내 GitHub 저장소로

`내작업/`은 이 저장소에 올라가지 않습니다. 처음 한 번 GitHub 에서 `sesac-step3-work`(Public) 저장소를 README 없이 빈 채로 만들고, `내작업` 폴더를 그 저장소와 잇습니다. `사용자이름`은 내 GitHub 사용자 이름입니다.

```bash
cd 내작업
git init
git branch -M main
git remote add origin https://github.com/사용자이름/sesac-step3-work.git
git config core.quotepath false
git add .
git commit -m "Step3 내작업 시작"
git push -u origin main
```

다음부터는 `내작업` 폴더에서 `git add .`, `git commit -m "..."`, `git push`로 올리고, 과제는 플로우업에 과제를 한 폴더의 주소(예: `https://github.com/사용자이름/sesac-step3-work/tree/main/day16_FastAPI_Layered/day16_hw_01_virtual_idol`)를 냅니다. `git config core.quotepath false`는 `git status`가 한글 폴더 이름을 숫자 대신 글자로 보여 주게 합니다. `.env`, `.venv`, 대화 기록 파일(`checkpoint.db`), 로그 파일은 `업데이트.py`가 만든 `내작업/.gitignore`가 막아 올라가지 않습니다.

### 18일차의 새 저장소

18일차 실습 02와 과제는 `내작업`에 올리지 않고, 각각 새 GitHub 저장소 `shop-ci`와 `idol-chatbot`을 만들어 합니다. 새 저장소에서는 main 을 보호하므로 브랜치에서 작업하고 PR 로 병합합니다. 만드는 방법은 두 폴더의 `README.md`에 있습니다. `내작업`은 전처럼 main 에 바로 push 합니다. 19일차 과제는 `idol-chatbot`에서 이어서 하고, 실습 01, 실습 02, 과제의 Next.js 화면은 새 저장소 `shop-backend`, `shop-front`, `idol-front`를 만들어 합니다. 파일은 `uv run 복사.py shop-backend`처럼 폴더 이름을 적어 복사합니다. 20일차부터 이미 만든 저장소에 그날 파일을 더할 때는 `uv run 복사.py 20 shop-backend`처럼 일차를 앞에 적습니다.

## 꼬였을 때

원본 파일을 고쳐 `git pull`이 막히거나, 원본 폴더에서 commit 했거나, 다른 브랜치로 옮겨 갔으면 저장소 폴더에서 `uv run 업데이트.py`를 실행합니다. 바뀐 파일을 `.백업/날짜_시각/`에 보관한 뒤 원본을 서버와 똑같이 되돌립니다. `내작업/`은 건드리지 않습니다.

## 폴더 구조

```
.env                        키(직접 만듦, 모든 실습 폴더가 함께 읽음)
pyproject.toml, uv.lock     패키지 목록(모든 실습 폴더가 함께 씀)
.venv/                      uv sync 가 만드는 파이썬 환경
업데이트.py                 새 자료 받기, 환경 맞추기, 내작업 복사
복사.py                     19일차부터 실습 파일을 다른 저장소 폴더로 복사
day16_FastAPI_Layered/      16일차 원본(고치지 않음)
day17_LangGraph_SSE/        17일차 원본(고치지 않음)
day18_CI/                   18일차 원본(고치지 않음)
day19_Docker_CD/            19일차 원본(고치지 않음)
day20_Observability/        20일차 원본(고치지 않음)
내작업/                     내가 실습하는 곳(업데이트.py 가 만듦, 이 저장소에는 올라가지 않음)
  .gitignore                .env, .venv, checkpoint.db, 로그를 올리지 않게 함
  day16_FastAPI_Layered/
    day16_01_fastapi_basics/   실습 01 FastAPI 기초(단계별 파일 01~03)
    day16_02_shop_routers/     실습 02 쇼핑몰 API(routers/, 페이지네이션, docs/ 교재)
    day16_03_layered_service/  실습 03 계층으로 나눈 쇼핑몰 서비스(app/, front/, shop.db)
    day16_hw_01_virtual_idol/  과제 01 바이브코딩 버추얼 아이돌 챗봇
  day17_LangGraph_SSE/
    day17_01_graph_async_sse/  실습 01 Mock 모델, 비동기, SSE(단계별 파일 01~04, docs/ 교재)
    day17_02_shop_streaming/   실습 02 쇼핑몰 실시간 상담(app/, front/, shop.db)
    day17_hw_01_idol_live/     과제 01 바이브코딩 버추얼 아이돌 실시간 대화
  day18_CI/
    day18_01_code_checks/      실습 01 린트, 타입 검사, 테스트(단계별 파일 01~03, docs/ 교재)
    day18_02_shop_ci/          실습 02 쇼핑몰의 테스트와 CI(tests/, .github/workflows/ci.yml, docs/ 교재)
    day18_hw_01_idol_ci/       과제 01 바이브코딩 버추얼 아이돌 챗봇의 테스트와 CI
  day19_Docker_CD/
    day19_01_shop_deploy/      실습 01 쇼핑몰 배포와 CD(shop-backend 저장소로 만들어 씀, docs/deploy/ 교재)
    day19_02_shop_front/       실습 02 쇼핑몰의 Next.js 화면과 Vercel 배포(shop-front 저장소로 만들어 씀)
    day19_hw_01_idol_deploy/   과제 01 바이브코딩 버추얼 아이돌 챗봇 배포와 CD, Next.js 화면(idol-chatbot, idol-front)
    day19_weekend_miniapp/     주말 과제 미니 앱의 배포 파일(sesac-miniapp 으로 복사해 씀)
  day20_Observability/
    day20_01_bookstore/        실습 01 온라인 서점의 기록과 LLM 게이트웨이(단계별 파일 01~03, docs/ 교재)
    day20_02_shop_observability/  실습 02 쇼핑몰의 상담 기록과 배송 조회(shop-backend 에 더해 씀)
    day20_hw_01_idol_trace/    과제 01 바이브코딩 버추얼 아이돌 챗봇의 대화 기록(idol-chatbot 에서 이어서 함)
```
