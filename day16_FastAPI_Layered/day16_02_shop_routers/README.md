# 16일차 실습 02 쇼핑몰 API 와 routers

실습 01 에서 배운 것으로 쇼핑몰 API 를 만듭니다. 실제 서비스처럼 주소 묶음마다 파일을 나누고, 상품과 후기를 한 쪽씩 보냅니다. Upstage API 키는 쓰지 않습니다.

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
| 1 | `main.py`, `routers/` | 주소 묶음마다 파일 나누기, 묶음 전체에 의존성 붙이기 | [1단계](docs/shop_api.md#1단계-주소-묶음별-파일-분리) | 1 |
| 2 | `routers/products.py`, `posts.py`, `categories.py` | 페이지네이션, 상품 사진 보내기 | [2단계](docs/shop_api.md#2단계-페이지네이션과-상품-사진) | 2~4 |

## 02. 실행

실습 01 의 서버를 `Ctrl+C` 로 끈 뒤 같은 터미널에서 이 폴더로 옮겨 서버를 켭니다.

```bash
cd ../day16_02_shop_routers
uv run uvicorn main:app
```

새 터미널에서 시작하면 `cd 내작업/day16_FastAPI_Layered/day16_02_shop_routers` 로 옮깁니다. 교재 `docs/shop_api.md` 를 열고, 단계마다 예시를 먼저 실행한 뒤 TODO 를 채웁니다. 이 폴더의 요청은 이 폴더의 `requests.http` 에서 보냅니다.

## 03. 실습 03 으로 넘어가기

서버를 끄고 `day16_03_layered_service` 폴더로 넘어갑니다. 같은 쇼핑몰을 하는 일에 따라 계층으로 나누고 로그인, 주문, 상담 에이전트, Streamlit 화면을 더한 서비스입니다.

| 이 폴더 | `day16_03_layered_service` |
|---|---|
| `main.py` | `app/main.py` |
| `routers/`, `schemas.py` | `app/api/` |
| `deps.py` 의 DB 연결, 관리자 확인 | `app/api/deps.py` 의 DB 연결, 회원과 관리자 확인 |
| 엔드포인트 함수 안의 SQL | `app/db/` (데이터 접근 계층) |
| 없음 | `app/services/` (서비스 계층), `app/agents/` (에이전트 계층), `front/` (화면) |

## 04. 데이터 출처

- 상품 60개와 사진(`shop.db` 의 `products` 테이블, `images/`): [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html) 에서 가구, 조명, 화분을 골랐습니다. 상품 정보와 사진은 Amazon.com 이 제공했고, 데이터 셋은 Matthieu Guillaumin, Thomas Dideriksen, Kenan Deng, Himanshu Arora(Amazon.com), Jasmine Collins, Jitendra Malik(UC Berkeley)이 만들었습니다. 라이선스는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 입니다. 상품 이름은 짧은 한국어로 고쳤고, 원본에 가격이 없어 가격은 넣지 않았습니다.
- 후기 40건(`shop.db` 의 `posts` 테이블): Step2 의 13일차에 쓴 쿠팡 상품 후기에서 골랐습니다. 작성자 정보는 없습니다. 후기의 권리는 쿠팡과 작성자에게 있으므로 수업 실습에만 씁니다.
