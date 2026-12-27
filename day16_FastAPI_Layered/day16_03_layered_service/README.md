# 16일차 실습 03 계층으로 나눈 쇼핑몰 서비스

실습 02 의 쇼핑몰을 역할에 따라 계층으로 나누고, 회원 가입과 로그인, 주문, 상담 에이전트를 더한 서비스입니다. 화면은 `front/` 의 Streamlit 앱입니다. 따로 실행하고, API 에 요청을 보내 상품 정보와 상담 답을 받습니다. 먼저 완성된 서비스를 실행해 보고, 계층마다 코드를 더해 주문 취소 기능을 만듭니다.

<img src="docs/images/layers.webp" width="720" alt="요청이 API 계층, 서비스 계층, 에이전트 계층, 데이터 접근 순서로 지나고 공용 app/core 를 함께 쓰는 그림">

위 계층은 아래 계층을 부르고, 아래 계층은 위 계층을 부르지 않습니다. 실습 02 의 엔드포인트 함수 하나가 하던 일은 이렇게 나뉩니다.

| 하는 일 | 실습 02 | 실습 03 |
|---|---|---|
| 요청 받기, 상태 코드 정하기 | `routers/` 의 엔드포인트 함수 | `app/api/` |
| 쪽수 계산 | `routers/` 의 엔드포인트 함수 | `app/services/` |
| SQL 실행 | `routers/` 의 엔드포인트 함수 | `app/db/` |
| 로그인, 주문 | 없음 | `app/api/`, `app/services/`, `app/db/` |
| 상담 | 없음 | `app/agents/` |

SQL 이 `app/db/` 에 모여 있어, 상품을 읽는 함수 하나를 상품 목록 API 와 상담 에이전트가 함께 씁니다.

## 01. 파일 구조

```text
day16_03_layered_service/
├── README.md                    # 실습 안내
├── requests.http                # 단계마다 보낼 요청
├── shop.db                      # 회원, 로그인 토큰, 상품, 주문이 든 SQLite DB
├── app/
│   ├── main.py                  # 앱 만들기, APIRouter 등록, 로그 형식
│   ├── api/                     # [API 계층]
│   │   ├── auth.py              # POST /signup, POST /login, GET /me
│   │   ├── products.py          # GET /products, GET /products/{product_number}
│   │   ├── orders.py            # 주문하기, 내 주문 목록, 주문 취소하기 (TODO 3)
│   │   ├── admin.py             # 관리자의 재고 채우기
│   │   ├── chat.py              # POST /chat
│   │   ├── health.py            # GET /health
│   │   ├── deps.py              # 요청마다 DB 연결, 회원과 관리자 확인
│   │   └── schemas.py           # 요청 스키마와 응답 스키마
│   ├── services/                # [서비스 계층]
│   │   ├── auth_service.py      # 회원 가입, 비밀번호 확인, 토큰 발급
│   │   ├── product_service.py   # 쪽수 계산, 재고 채우기
│   │   ├── order_service.py     # 주문 규칙, 주문 취소하기 (TODO 2)
│   │   └── chat_service.py      # 에이전트에 질문하고 답 받기
│   ├── agents/                  # [에이전트 계층]
│   │   ├── shop_agent.py        # 상담 에이전트
│   │   ├── tools.py             # 상품 찾기, 내 주문 찾기 도구
│   │   └── prompts.py           # 시스템 프롬프트
│   ├── db/                      # [데이터 접근 계층]
│   │   ├── connection.py        # DB 연결, 테이블 설명
│   │   ├── user_store.py        # users, sessions 테이블
│   │   ├── product_store.py     # products 테이블
│   │   └── order_store.py       # orders 테이블 (TODO 1)
│   └── core/                    # [공용]
│       ├── config.py            # 설정, 저장소 맨 위 .env 찾기
│       └── deps.py              # 설정, 모델, 에이전트를 앱이 켜질 때 한 번 만들기
├── front/
│   └── app.py                   # Streamlit 화면 (TODO 4)
├── images/                      # 상품 사진
└── docs/images/                 # 이 안내에 쓴 그림
```

## 02. 준비와 실행

실습 저장소를 받고 `.env` 와 `내작업/` 을 만드는 준비는 강의 사이트의 문서 "16일차 함께 따라 하기 실습"을 따라 진행합니다. 저장소 맨 위 `.env` 에 `UPSTAGE_API_KEY` 가 있어야 서버가 켜집니다. 상담 에이전트를 앱이 켜질 때 만들기 때문입니다.

실습 02 의 서버를 `Ctrl+C` 로 끄고, 같은 터미널에서 이 폴더로 이동해 서버를 켭니다. 새 터미널에서 시작하면 `cd 내작업/day16_FastAPI_Layered/day16_03_layered_service` 로 옮깁니다.

```bash
cd ../day16_03_layered_service
uv run uvicorn app.main:app
```

- 자동 문서: http://127.0.0.1:8000/docs
- 코드를 고치면 서버를 `Ctrl+C` 로 끄고 다시 켭니다
- 요청은 `requests.http` 에서 **Send Request** 를 눌러 보냅니다. 로그인 요청을 먼저 보내면 받은 토큰이 아래 요청에 들어갑니다
- REST Client 를 설치하지 못했으면 같은 요청을 `/docs` 에서 보냅니다. **Authorize** 버튼에 로그인으로 받은 토큰을 넣습니다
- 주문하거나 재고를 채우면 `shop.db` 가 바뀝니다. 처음으로 되돌리려면 서버를 끄고, 저장소의 `day16_FastAPI_Layered/day16_03_layered_service/shop.db` 로 이 폴더의 `shop.db` 를 덮어씁니다

## 03. 연습용 계정

`shop.db` 에 계정 다섯 개와 주문 다섯 건이 들어 있습니다.

| 아이디 | 비밀번호 | 역할 |
|---|---|---|
| `hong` | `hong1234` | 고객 |
| `lee` | `lee1234` | 고객 |
| `kim` | `kim1234` | 고객 |
| `park` | `park1234` | 고객, 주문 없음 |
| `admin` | `admin1234` | 관리자 |

- **회원 가입:** 화면이나 `POST /signup` 으로 새 계정을 만듭니다. 새 계정의 역할은 고객입니다. 비밀번호는 해시로 저장합니다
- **로그인 토큰:** 로그인하면 발급되고 1시간 뒤 만료됩니다. 로그인이 필요한 요청에 `Authorization: Bearer 토큰` 헤더로 보냅니다

## 04. 먼저 시연하기

### 1단계 화면에서 써 보기

API 서버를 켜 둔 채 새 터미널을 열고, 이 폴더로 옮겨 화면을 켭니다.

```bash
uv run streamlit run front/app.py
```

<img src="docs/images/front.webp" width="720" alt="브라우저는 Streamlit 서버의 화면을 보고, Streamlit 서버는 FastAPI 서버에 주문을 보내고, FastAPI 서버는 shop.db 를 읽고 고치는 그림">

- [ ] http://localhost:8501 에서 분류와 쪽을 바꿔 가며 상품 보기
- [ ] **회원 가입** 에서 내 계정을 만들고 로그인하기. 내 주문이 비어 있는 것을 보고 로그아웃합니다
- [ ] `hong` 으로 로그인해 상품을 주문하고, 재고가 줄고 **내 주문** 에 주문이 나오는 것 보기
- [ ] **상담** 에서 "재고가 넉넉한 의자 추천해 줘", "내가 주문한 상품 알려 줘" 라고 질문하기
- [ ] `admin` 으로 로그인해 **관리자** 에서 품절인 5번 상품의 재고 채우기

### 2단계 요청을 보내고 계층 따라가기

- [ ] `requests.http` 의 2단계 요청을 차례로 보내고 상태 코드 보기. 토큰이 없으면 401, 관리자가 아니면 403, 이미 있는 아이디로 가입하거나 재고가 모자라면 409 입니다
- [ ] 주문하기 요청 하나를 보내고, 서버 터미널에서 `app.api.orders`, `app.services.product_service`, `app.services.order_service`, `app.db.product_store`, `app.db.order_store` 로그 찾기
- [ ] 같은 순서로 `create_order` → `place_order` → `decrease_stock`, `add_order` 코드 읽기
- [ ] 상담 요청을 보내고 `app.agents.tools` 로그 보기. `get_my_orders` 에는 회원 번호 인자가 없습니다. 로그인한 회원의 번호를 코드가 넘겨주므로 모델이 다른 회원의 주문을 읽을 수 없습니다

상담 답이 `Model call limits exceeded` 로 시작하면 모델 호출 횟수가 상한인 4번에 이른 것입니다. 질문을 나눠 다시 보냅니다.

## 05. 추가 기능 만들기: 주문 취소

내 주문을 취소하고 재고를 되돌리는 기능입니다. 아래 계층부터 한 곳씩 만들고, TODO 3 까지 채운 뒤 요청을 보내 확인합니다.

| TODO | 계층 | 파일과 함수 | 만들 것 |
|---|---|---|---|
| 1 | 데이터 접근 | `app/db/order_store.py` 의 `cancel_order` | 주문 상태를 취소로 바꾸는 SQL 실행 |
| 2 | 서비스 | `app/services/order_service.py` 의 `cancel_order` | 상태 바꾸기와 재고 되돌리기를 트랜잭션 하나로 묶기 |
| 3 | API | `app/api/orders.py` 의 `cancel_order` | `POST /orders/{order_number}/cancel`, 취소할 수 없으면 404 |
| 4 | 화면 | `front/app.py` 의 `show_order` | 취소 버튼 |

필요한 import 는 적혀 있습니다. TODO 3 은 데코레이터부터 적습니다. `pass` 가 있으면 지우고 본문을 채웁니다.

### 3단계 데이터 접근 계층과 서비스 계층

- [ ] TODO 1 `app/db/order_store.py` 의 `cancel_order` 채우기. SQL 의 `user_number` 조건은 다른 회원의 주문을, `status` 조건은 이미 취소한 주문을 제외합니다
- [ ] TODO 2 `app/services/order_service.py` 의 `cancel_order` 채우기. 위의 `place_order` 와 같은 구조입니다

### 4단계 API 계층

- [ ] TODO 3 `app/api/orders.py` 의 `cancel_order` 채우기
- [ ] 서버를 다시 켜고 고객 로그인 요청을 보낸 뒤, `requests.http` 의 4단계 요청으로 7번 상품의 재고 보기
- [ ] 5번 주문(7번 상품 2개)을 취소하면 200 이고, 7번 상품의 재고가 2개 늘어난 것 보기
- [ ] 같은 주문을 한 번 더 취소하면 404 인 것 보기
- [ ] 다른 회원의 2번 주문을 취소하면 404 인 것 보기. `detail` 이 `Not Found` 이면 주소를 찾지 못한 것이므로 TODO 3 의 데코레이터를 봅니다

5번 주문의 첫 취소부터 404 이면 TODO 1, 2 에 `pass` 가 남았거나 `return` 이 빠졌는지 봅니다.

### 5단계 화면

- [ ] TODO 4 `front/app.py` 의 `show_order` 채우고 브라우저 새로 고치기. 새로 고치면 다시 로그인합니다
- [ ] **내 주문** 에서 취소 버튼을 눌러 상태가 취소로 바뀌고 재고가 늘어나는 것 보기

## 06. 다른 기능을 더할 때

배송 조회나 찜하기 같은 기능도 같은 순서로 더합니다.

1. 필요한 데이터를 정하고, SQL 을 실행하는 함수를 `app/db/` 에 만듭니다
2. 함께 저장할 데이터와 지킬 규칙을 `app/services/` 에 만듭니다
3. 요청과 응답 스키마, 상태 코드를 정해 `app/api/` 에 엔드포인트를 만듭니다
4. `requests.http` 로 성공하는 요청과 실패하는 요청을 확인합니다
5. 화면이 필요하면 `front/` 에, 상담에서도 쓰려면 `app/agents/tools.py` 에 더합니다

## 07. 확인할 것

- [ ] SQL 은 `app/db/` 에만, 상태 코드는 `app/api/` 에만 있습니다
- [ ] 내 주문을 취소하면 재고가 되돌아오고, 같은 주문을 두 번 취소할 수 없습니다
- [ ] 화면에서 주문하고 취소할 수 있습니다

## 데이터 출처

상품 60개와 사진은 실습 02 와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤습니다. 만든 사람은 실습 02 의 README 에 적었습니다. 재고와 회원, 주문은 연습용으로 지어낸 값입니다.
