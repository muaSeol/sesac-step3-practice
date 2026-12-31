# 20일차 실습 02 쇼핑몰의 상담 기록하기

배포한 쇼핑몰의 상담을 Langfuse 에 기록합니다. 주문을 문의하면 배송 상태까지 답하도록 택배사 서버도 더합니다. 배포한 뒤 택배사 서버를 일부러 느리게 하거나 실패하게 해, 기록에서 원인을 찾습니다.

<img src="docs/images/structure.webp" width="720" alt="VM 의 nginx, app, db, courier 네 컨테이너. app 은 배송 상태를 courier 에 묻고, 상담 기록을 VM 밖의 Langfuse 에 보냄. 인터넷에서는 nginx 의 80번 포트에만 접속함">

## 01. 더하거나 바꾼 파일

| 파일 | 달라진 것 | TODO |
|---|---|---|
| `app/agents/shop_graph.py`, `app/agents/prompts.py` | 주문 문의에 배송 조회 노드 `check_delivery` 를 더함 | TODO 4 |
| `app/core/deps.py`, `app/core/config.py` | 앱이 켜질 때 Langfuse 와 택배사 서버에 요청을 보낼 client 를 만들고, 꺼질 때 남은 기록을 보냄. 기록을 보내기 전에 전화번호를 가림 | TODO 5 |
| `app/services/chat_service.py` | 상담을 Langfuse 에 기록하고, 추천한 상품에 재고가 있는지 점수로 남김 | - |
| `courier/main.py` | 택배사 서버. 주문 번호를 받아 배송 상태를 돌려줌 | - |
| `compose.yaml` | 택배사 서버 `courier` 를 더함. 이 파일은 복사하지 않고 03절에서 직접 고침 | - |
| `app/api/chat.py`, `app/api/schemas.py` | `POST /chat` 의 응답에 찾은 내용, 거쳐 간 노드의 이름, 기록 번호를 더함 | - |
| `tests/` | 배송 조회와 전화번호 가리기의 테스트. 배송 조회에는 택배사 서버 대신 정해 둔 응답을 넣음 | - |
| `pyproject.toml`, `uv.lock`, `.env.example` | 패키지 `langfuse` 와 환경 변수 세 개를 더함 | - |
| `requests.http`, `docs/api-spec.html` | 배송을 묻는 상담 요청과 바뀐 응답을 더함 | - |

주문 문의는 이제 질문 분류 → 주문 찾기 → **배송 조회** → 답 쓰기 순서로 처리합니다. 택배사 서버가 답하지 못하면 배송 상태 자리에 "배송 상태를 확인하지 못했습니다" 를 적고, 나머지 답은 그대로 씁니다.

## 02. 시작하기

- [ ] VM 이 중지돼 있으면 시작하고, 브라우저에서 `http://고정외부IP/version` 이 열리는지 보기
- [ ] `shop-backend` 의 main 을 최신으로 만들고, 새 브랜치에 오늘 파일 복사하기

  **내 컴퓨터**

  ```bash
  cd ~/sesac/shop-backend
  git switch main
  git pull
  git switch -c observability
  uv run ../sesac-step3-practice/복사.py 20 shop-backend
  uv sync
  ```

  | 명령 | 하는 일 |
  |---|---|
  | `git switch main`, `git pull` | main 브랜치로 옮기고, GitHub 의 새 코드를 받음 |
  | `git switch -c observability` | 새 브랜치를 만들어 옮김 |
  | `복사.py 20 shop-backend` | 01절의 파일을 `compose.yaml` 만 빼고 복사하고, 실습 저장소의 `.env` 에 있는 Langfuse 의 값 세 개를 `shop-backend` 의 `.env` 에 더함 |
  | `uv sync` | `uv.lock` 에 적힌 패키지를 설치 |

- [ ] VS Code 에서 `shop-backend` 폴더를 열고, 왼쪽 **Source Control** 에서 바뀐 파일 보기

## 03. 직접 하기

- [ ] `app/services/chat_service.py` 의 `make_handler` 와 `make_config` 읽기. 실습 01 처럼 콜백과 `metadata` 를 넣은 완성 코드입니다
- [ ] TODO 4: `app/agents/shop_graph.py` 의 `check_delivery` 에서, 택배사 조회가 실패한 구간의 기록에 수준과 이유 남기기

  오류를 잡아 답을 계속 쓰면, 고객은 답을 받지만 기록에는 정상인 구간으로 남습니다. 수준을 `ERROR` 로 남겨야 실패한 구간을 골라 볼 수 있습니다.

- [ ] TODO 5: `app/core/deps.py` 의 `mask_phone` 에서 전화번호를 가리고, `get_langfuse` 의 `mask` 에 이 함수 넣기

  고객이 쓴 글은 VM 밖의 Langfuse 에 저장됩니다. 그래서 앱에서 가린 뒤 보냅니다. 노드마다 가리지 않고, 기록을 보내기 전에 한 곳에서 가립니다. 채운 뒤 전화번호가 가려지는지 테스트합니다.

  **내 컴퓨터**

  ```bash
  uv run pytest tests/test_mask.py
  ```

- [ ] 택배사 서버 더하기: `compose.yaml` 의 `db` 서비스 아래, `volumes:  # 볼륨의 이름` 위에 아래 내용을 붙여 넣기. `사용자이름` 은 `app` 의 `image` 와 똑같이 적습니다. `courier:` 는 `db:` 와 같은 칸에서 시작합니다

  ```yaml
    courier:  # 택배사 서버. 쇼핑몰이 배송 상태를 묻는 외부 서버의 역할을 합니다
      image: ghcr.io/사용자이름/shop-backend:${IMAGE_TAG:-latest}  # app 과 같은 이미지입니다. 실행하는 명령만 다릅니다
      command: uvicorn courier.main:app --host 0.0.0.0 --port 8000  # Dockerfile 의 CMD 대신 실행할 명령
      restart: unless-stopped
      environment:
        COURIER_DELAY: ${COURIER_DELAY:-0}  # 응답하기 전에 기다리는 시간(초). 값이 없으면 0 입니다
        COURIER_FAIL_RATE: ${COURIER_FAIL_RATE:-0}  # 실패할 확률. 값이 없으면 0 입니다
  ```

  `courier` 에는 `ports` 를 적지 않아 VM 밖에서는 접속할 수 없습니다. `app` 은 `http://courier:8000` 으로 접속합니다.

- [ ] 린트, 포맷, 타입 검사하기

  **내 컴퓨터**

  ```bash
  uv run ruff check --fix
  uv run ruff format
  uv run mypy app
  ```

  차례로 린트, 포맷, 타입 검사입니다. 앞의 두 명령은 고칠 수 있는 것을 자동으로 고칩니다. 나머지 테스트는 PostgreSQL 이 있는 GitHub Actions 에서 실행합니다.

## 04. 배포하기

- [ ] 새 값이 든 `.env` 를 VM 으로 복사하기. PR 을 병합하기 전에 합니다

  **내 컴퓨터**

  ```bash
  scp -i $HOME/.ssh/shop-vm .env student@고정외부IP:shop-backend/.env
  ```

- [ ] 브랜치를 올리고 PR 열기

  **내 컴퓨터**

  ```bash
  git add .
  git commit -m "상담 기록과 배송 조회 추가"
  git push -u origin observability
  ```

- [ ] PR 의 `check` 가 통과하면 병합하고, **Actions** 탭에서 `deploy` 의 `배포 성공` 보기
- [ ] VM 에서 네 컨테이너가 실행 중인지, 앱이 Langfuse 의 키를 읽었는지 보기

  **VM**

  ```bash
  cd ~/shop-backend
  # nginx, app, db, courier 의 상태를 봅니다
  docker compose ps
  # 앱의 로그에서 Langfuse 가 나오는 줄만 봅니다
  docker compose logs app | grep Langfuse
  ```

  로그에 `상담 기록을 Langfuse 에 보냅니다` 가 나오면 키를 읽은 것입니다.

## 05. 느린 답과 실패한 조회 찾기

- [ ] 19일차에 배포한 화면에서 `hong` 으로 로그인해 "주문한 의자 언제 와요?" 라고 묻고, 진행 상황에 "배송 상태를 확인하고 있습니다" 가 나오는지 보기. 화면이 없으면 `requests.http` 의 배송 요청을 보냅니다
- [ ] Langfuse 에서 방금 한 상담의 기록을 열어 노드마다 걸린 시간 보기. 서점의 기록과 섞여 있으면 환경(**Environment**)을 `production` 으로 고릅니다
- [ ] 택배사 서버의 응답을 7초 늦추기

  **VM**

  ```bash
  # COURIER_DELAY 의 값을 7로 정해 courier 컨테이너만 다시 만듭니다
  COURIER_DELAY=7 docker compose up -d courier
  ```

- [ ] 같은 질문을 다시 하고, 두 기록을 비교해 시간이 늘어난 구간 찾기
- [ ] 이번에는 택배사 서버가 항상 실패하게 하기

  **VM**

  ```bash
  # COURIER_FAIL_RATE 는 실패할 확률입니다. 1 이면 모든 요청에 상태 코드 503(서버를 쓸 수 없음)으로 답합니다
  COURIER_FAIL_RATE=1 docker compose up -d courier
  ```

- [ ] "주문한 의자 언제 와요? 제 번호는 010-1234-5678 이에요" 라고 묻고, 답에 배송 상태를 확인하지 못했다고 나오는지 보기
- [ ] 방금 한 상담의 기록에서 `check_delivery` 를 눌러 **Error** 와 실패한 이유가 있는지, 전화번호가 `[전화번호]` 로 바뀌었는지 보기

  <img src="docs/images/error_trace.webp" width="720" alt="실패한 상담의 기록. 왼쪽 목록의 check_delivery 옆에 Error 가 붙어 있고, 오른쪽에 503 오류의 내용과 전화번호가 가려진 질문이 보임">

- [ ] **Tracing** 의 검색창에서 `isRootObservation:true` 를 지우고 `level:ERROR` 를 입력해, 실패한 구간만 모아 보기. 지운 조건은 상담마다 맨 위 구간만 보여 주는 조건입니다
- [ ] 택배사 서버를 원래대로 되돌리기

  **VM**

  ```bash
  # 값을 정하지 않으면 늦추지 않고 실패하지 않는 서버로 다시 만듭니다
  docker compose up -d courier
  ```

## 06. 모델마다 비용 비교하기

Langfuse 는 토큰 수에 단가를 곱해 비용을 보여 줍니다. Solar 의 단가는 등록돼 있지 않아 직접 적습니다. 등록한 뒤의 기록부터 비용이 나옵니다. 질문 유형을 고르는 Jev 는 기록에 토큰 수가 없어 비용에 들어가지 않습니다.

- [ ] Langfuse 의 **Settings > Model Definitions** 에서 두 모델의 단가 등록하기. 화면은 [Langfuse 가입과 키 발급](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-langfuse) 03절에 있습니다

  | 모델 | 적용할 모델 이름(Match pattern) | 입력(100만 토큰) | 출력(100만 토큰) |
  |---|---|---|---|
  | `solar-mini-4-5` | `(?i)^solar-mini-4-5` | 0.10달러 | 0.40달러 |
  | `solar-pro-4` | `(?i)^solar-pro-?4` | 0.30달러 | 1.20달러 |

  패턴의 `(?i)` 는 대소문자를 구분하지 않는다는 뜻, `^` 는 이름의 처음부터 비교한다는 뜻, `-?` 는 하이픈이 있어도 되고 없어도 된다는 뜻입니다. `solar-pro-4` 는 기록에 `solar-pro4-260806` 처럼 하이픈이 하나 빠진 이름으로 남습니다.

- [ ] 상담에서 "거실에 둘 화분 추천해 줘" 라고 묻고, 기록의 왼쪽 목록에서 `ChatUpstage` 를 눌러 토큰 수와 비용 보기. 위쪽의 `$0.00` 은 소수점 아래 두 자리까지만 보여 준 값이고, 자세한 값은 목록의 `ChatUpstage` 아래에 나옵니다
- [ ] 답을 쓰는 모델 바꾸기: 내 컴퓨터의 `.env` 에 `ANSWER_MODEL=solar-pro-4` 를 더하고, 04절의 `scp` 로 VM 에 복사한 뒤 앱을 다시 만들기

  **VM**

  ```bash
  # 바뀐 .env 의 값으로 app 컨테이너를 다시 만들고, nginx 를 다시 연결합니다
  docker compose up -d
  ```

  이렇게 직접 켜면 `/version` 의 `deployed_at` 은 `unknown` 으로 나옵니다. 다음 자동 배포 때 다시 채워집니다.

- [ ] 새 대화에서 같은 질문을 하고, 두 기록의 답, 걸린 시간, 비용 비교하기
- [ ] 내 컴퓨터의 `.env` 에서 `ANSWER_MODEL` 줄을 지우고, `.env` 를 다시 VM 에 복사한 뒤 `docker compose up -d` 를 실행해 되돌리기
- [ ] 왼쪽 메뉴 **Home** 에서 지난 7일의 기록 수(**Traces**), 전체 비용(**Model cost**), 모델마다 쓴 비용(**Cost by model**) 보기

## 07. 확인할 것

- [ ] 배포한 쇼핑몰의 상담이 Langfuse 에 남고, 회원 번호와 대화 번호가 보입니다
- [ ] 택배사 서버를 느리게 했을 때 늘어난 시간이 `check_delivery` 에 있습니다
- [ ] 택배사 조회가 실패한 상담의 `check_delivery` 에 **Error** 와 이유가 있습니다
- [ ] 기록에서 전화번호가 `[전화번호]` 로 보입니다
- [ ] 답에 상품 번호가 나온 추천 기록에 점수 `추천한 상품의 재고` 가 있습니다
- [ ] 두 모델의 비용을 비교했고, 택배사 서버와 답을 쓰는 모델을 원래대로 되돌렸습니다
