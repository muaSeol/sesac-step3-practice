# 16일차 실습 02 쇼핑몰 API 와 routers

실습 01 에서 배운 것으로 쇼핑몰 API 를 만듭니다. 실제 서비스처럼 주소 묶음마다 `APIRouter` 를 만들어 파일을 나눕니다. Upstage API 키는 쓰지 않습니다.

## 01. 파일 안내

```text
day16_02_shop_routers/
├── main.py             앱 만들기, APIRouter 등록
├── routers/
│   ├── products.py     /products
│   ├── categories.py   /categories
│   ├── posts.py        /posts
│   └── admin.py        /admin (관리자 키 필요)
├── schemas.py          요청 스키마와 응답 스키마
├── deps.py             의존성: DB 연결, 관리자 확인
├── db.py               DB 연결(제공 파일, 고치지 않음)
├── shop.db             SQLite DB(상품 60개, 후기 40건, 관리자 키)
├── images/             상품 사진 60장
├── docs/               교재(shop_api.md)와 교재 그림
└── requests.http       보낼 요청
```

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `main.py`, `routers/` | `APIRouter` 선언하고 등록하기, 묶음 전체에 의존성 붙이기 | [1단계](docs/shop_api.md#1단계-주소-묶음별-파일-분리) | 1, 2 |
| 2 | `routers/products.py`, `posts.py`, `categories.py` | 페이지네이션, 상품 사진 보내기 | [2단계](docs/shop_api.md#2단계-페이지네이션과-상품-사진) | - |

## 02. 실행

실습 01 의 서버를 `Ctrl+C` 로 끈 뒤 같은 터미널에서 이 폴더로 옮겨 서버를 켭니다.

```bash
cd ../day16_02_shop_routers
uv run uvicorn main:app
```

새 터미널에서 시작하면 `cd 내작업/day16_FastAPI_Layered/day16_02_shop_routers` 로 옮깁니다. 교재 `docs/shop_api.md` 의 1단계를 읽고 예시를 실행한 뒤 아래 TODO 를 합니다. TODO 를 마치면 교재 2단계로 넘어갑니다. 이 폴더의 요청은 이 폴더의 `requests.http` 에서 보냅니다.

## 03. TODO 관리자 라우터 만들기

상품, 후기, 분류 라우터는 완성되어 있습니다. 먼저 `requests.http` 의 "완성된 라우터" 요청을 보내 봅니다. 그다음 `routers/admin.py` 의 관리자 라우터를 직접 만들어 앱에 등록합니다. SQL 과 함수 본문은 채워져 있습니다.

```python
# routers/products.py
router = APIRouter(prefix="/products", tags=["상품"])  # ① 라우터 선언

@router.get("/{product_number}")  # ② 데코레이터. GET /products/9 요청을 받음
def read_product(product_number: int, connection: ShopConnectionDep) -> Product:
    ...

# main.py
app.include_router(products.router)  # ③ 앱에 등록
```

코드를 고친 뒤에는 서버를 `Ctrl+C` 로 끄고 다시 켭니다.

### TODO 1 라우터 선언하고 등록하기

**목표:** 관리자 키가 있어야 쓸 수 있는 `/admin` 라우터를 만들고 앱에 등록합니다.

- [ ] `requests.http` 의 TODO 1-1 요청을 보내 404 인지 보기. `/admin` 라우터가 아직 앱에 없기 때문입니다
- [ ] `routers/admin.py` 의 `router = ...` 에서 `...` 을 지우고 `APIRouter` 선언하기. `prefix` 는 `/admin`, `tags` 는 `관리자`, `dependencies` 는 `[Depends(require_admin)]`
- [ ] `main.py` 에서 `admin` 을 import 하고 라우터 등록하기
- [ ] 서버를 다시 켜고 `/docs` 에 `관리자` 묶음이 생겼는지 보기
- [ ] TODO 1-1 부터 1-4 까지 차례로 보내, 키가 없거나 일반 고객 키이면 401, 관리자 키이면 200 이고 이름이 바뀌었는지 보기

### TODO 2 후기 지우기 연결하기

**목표:** `delete_post` 함수가 `DELETE /admin/posts/{post_number}` 요청을 받게 합니다.

- [ ] `delete_post` 위에 데코레이터 적기. `prefix` 가 붙이는 `/admin` 은 빼고 적습니다
- [ ] 서버를 다시 켜고 TODO 2 요청을 차례로 보내, 일반 고객 키는 401, 관리자 키는 200, 한 번 더 지우면 404 인지 보기

두 함수에는 키를 확인하는 코드가 없습니다. `dependencies` 에 넣은 관리자 확인이 함수보다 먼저 실행되어, 관리자 키가 없거나 틀리면 요청을 막습니다.

`shop.db` 를 처음 상태로 되돌리려면 서버를 끄고, 저장소 맨 위의 원본 폴더 `day16_FastAPI_Layered/day16_02_shop_routers/` 에 있는 `shop.db` 를 `내작업/` 의 같은 폴더에 덮어씁니다.

## 04. 실습 03 으로 넘어가기

서버를 끄고 `day16_03_layered_service` 폴더로 넘어갑니다. 같은 쇼핑몰을 하는 일에 따라 계층으로 나누고 로그인, 주문, 상담 에이전트, Streamlit 화면을 더한 서비스입니다.

| 이 폴더 | `day16_03_layered_service` |
|---|---|
| `main.py` | `app/main.py` |
| `routers/`, `schemas.py` | `app/api/` |
| `deps.py` 의 DB 연결, 관리자 확인 | `app/api/deps.py` 의 DB 연결, 회원과 관리자 확인 |
| 엔드포인트 함수 안의 SQL | `app/db/` (데이터 접근 계층) |
| 없음 | `app/services/` (서비스 계층), `app/agents/` (에이전트 계층), `front/` (화면) |

## 05. 데이터 출처

- 상품 60개와 사진(`shop.db` 의 `products` 테이블, `images/`): [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html) 에서 가구, 조명, 화분을 골랐습니다. 상품 정보와 사진은 Amazon.com 이 제공했고, 데이터 셋은 Matthieu Guillaumin, Thomas Dideriksen, Kenan Deng, Himanshu Arora(Amazon.com), Jasmine Collins, Jitendra Malik(UC Berkeley)이 만들었습니다. 라이선스는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 입니다. 상품 이름은 짧은 한국어로 고쳤고, 원본에 가격이 없어 가격은 넣지 않았습니다.
- 후기 40건(`shop.db` 의 `posts` 테이블): Step2 의 13일차에 쓴 쿠팡 상품 후기에서 골랐습니다. 작성자 정보는 없습니다. 후기의 권리는 쿠팡과 작성자에게 있으므로 수업 실습에만 씁니다.
