# 실습 02 교재: 쇼핑몰 API

1단계에서는 주소 묶음별로 코드를 파일에 나눕니다. 2단계에서는 긴 목록을 한 쪽씩 보냅니다. 각 단계에서 예시를 먼저 실행한 뒤 TODO를 채웁니다. 요청은 `requests.http`에서 보냅니다.

## 1단계 주소 묶음별 파일 분리

코드: `main.py`, `routers/`, `schemas.py`, `deps.py`

### 한 파일에 코드를 모을 때의 문제

실습 01에서는 모든 엔드포인트를 한 파일에 두었습니다. 쇼핑몰에는 상품, 분류, 후기, 관리자 기능이 있습니다. 코드를 한 파일에 모으면 길어져서 고칠 곳을 찾기 어렵습니다. 여러 사람이 같은 파일을 고칠 때 충돌이 날 수도 있습니다. 주소 묶음별로 파일을 나누면 코드를 관리하기 쉽습니다.

<img src="images/routers.webp" width="720" alt="main.py 가 products, categories, posts, admin 네 파일의 APIRouter 를 등록하고, 요청 주소의 앞부분을 보고 맞는 파일의 함수로 보내는 그림">

**`APIRouter`**는 엔드포인트를 묶는 FastAPI 클래스입니다. 묶음마다 파일을 하나씩 만들고, `main.py`에서 앱에 등록합니다. LangGraph 수업에서 배운 Router와는 다릅니다.

| 파일 | 하는 일 |
|---|---|
| `main.py` | 앱을 만들고 주소 묶음과 사진 폴더 등록 |
| `routers/products.py` | `/products`: 상품 목록과 상품 상세 조회 |
| `routers/categories.py` | `/categories`: 분류별 상품 조회 |
| `routers/posts.py` | `/posts`: 후기 목록과 후기 상세 조회 |
| `routers/admin.py` | `/admin`: 관리자의 상품 이름 수정과 후기 삭제 |
| `schemas.py` | 여러 묶음에서 함께 쓰는 스키마 |
| `deps.py` | 여러 묶음에서 함께 쓰는 의존성: DB 연결, 관리자 확인 |

### 예시 코드 읽기

#### APIRouter 만들기

```python
# routers/products.py
router = APIRouter(prefix="/products", tags=["상품"])

@router.get("")                    # GET /products
@router.get("/{product_number}")   # GET /products/9
```

- `prefix`는 해당 `router`의 모든 주소 앞에 붙습니다. 데코레이터에는 `prefix` 뒤에 이어지는 주소만 적습니다.
- `tags`는 `/docs` 화면에서 엔드포인트를 묶어 보여 줄 때 사용하는 이름입니다.
- `@app.get`을 `@router.get`으로 바꾸어 사용합니다. 함수를 작성하는 방법은 같습니다.

#### 앱에 APIRouter 등록하기

```python
# main.py
from routers import admin, posts, products

app.include_router(products.router)
```

- 앱에 등록하지 않은 묶음의 주소로 요청하면 404 응답을 받습니다. 파일을 만들었는데 주소를 찾을 수 없다면 등록 코드를 먼저 확인합니다.

#### 묶음 전체에 의존성 적용하기

```python
# routers/admin.py
router = APIRouter(prefix="/admin", tags=["관리자"], dependencies=[Depends(require_admin)])
```

- `dependencies`에 적은 의존성은 해당 묶음의 모든 엔드포인트가 실행되기 전에 실행됩니다. 이 파일에 관리자 엔드포인트를 추가하면 관리자 확인도 함께 적용됩니다.
- 실습 01의 `CustomerDep`처럼 의존성이 반환한 값을 사용할 때는 함수의 인자로 받습니다. 통과 여부만 확인할 때는 `dependencies`에 넣습니다.

### 예시 실행하기

`uv run uvicorn main:app`으로 서버를 켭니다. 요청은 이 폴더의 `requests.http`에 있습니다.

- [ ] 브라우저에서 http://127.0.0.1:8000/docs 를 열고 엔드포인트가 상품, 후기 게시판, 관리자로 묶여 있는지 확인하기
- [ ] `GET /products/9`와 `GET /posts/39`를 보내고 서로 다른 파일의 함수가 응답하는지 확인하기
- [ ] 관리자 키 없이 한 번, 일반 고객 키(`hong-key`)로 한 번 상품 이름을 수정하고 둘 다 401 응답 확인하기. `hong-key`는 `admins` 테이블에 없어 `require_admin`에서 막힙니다
- [ ] 관리자 키로 상품 이름을 수정하고, `GET /products/9`를 다시 보내 바뀐 이름 확인하기

### 직접 하기

관리자가 후기를 삭제하는 엔드포인트를 만듭니다.

- [ ] TODO 1: `routers/admin.py`의 `delete_post`에 데코레이터와 본문 채우기
- [ ] 서버를 다시 켜고 관리자 키로 후기 40번을 삭제하면 200, 한 번 더 삭제하면 404, 일반 고객 키로 삭제하면 401 응답을 받는지 확인하기. `delete_post`에는 키를 확인하는 코드가 없지만 `dependencies`가 먼저 막습니다

`shop.db`를 처음 상태로 되돌리려면 서버를 끄고, 저장소 맨 위의 원본 폴더 `day16_FastAPI_Layered/day16_02_shop_routers/`에 있는 `shop.db`를 `내작업/`의 같은 폴더에 덮어씁니다.

## 2단계 페이지네이션과 상품 사진

코드: `routers/products.py`, `routers/posts.py`, `routers/categories.py`

### 긴 목록을 한꺼번에 보낼 때의 문제

실습 01의 `GET /books`는 60권을 한꺼번에 보냈습니다. 상품이 6만 개라면 응답이 커지고, 화면은 전체 응답을 받을 때까지 기다려야 합니다. **페이지네이션**은 목록을 쪽으로 나누어 요청한 쪽만 보내는 방법입니다. 쇼핑몰 목록 아래의 쪽 번호 1, 2, 3이 페이지네이션입니다.

### 요청한 쪽만 읽기

<img src="images/pagination.webp" width="720" alt="상품 60개를 10개씩 여섯 쪽으로 나누고, 3쪽을 요청하면 앞의 20개를 건너뛰고 10개를 읽는 그림">

건너뛸 항목의 개수는 `(page - 1) * size`로 계산합니다. SQL에서는 `OFFSET`으로 건너뛸 개수를, `LIMIT`으로 읽을 개수를 정합니다.

### 사진은 주소로 보내기

<img src="images/photos.webp" width="720" alt="브라우저가 상품 목록을 먼저 받고, 응답의 image_url 로 사진을 하나씩 따로 받는 그림">

- DB에는 **사진 파일 이름**만 저장합니다. 사진은 파일로 저장하고, `StaticFiles`를 사용해 `/images` 아래의 주소로 보냅니다.
- 응답의 `image_url`은 사진을 받을 수 있는 주소입니다. 목록 JSON에 사진을 담지 않으므로 목록 응답의 크기가 작습니다.

### 예시 코드 읽기

```python
page: Annotated[int, Query(ge=1, le=10000)] = 1,
size: Annotated[int, Query(ge=1, le=40)] = 8,
```

- `Query(...)`는 쿼리 스트링으로 받는 값의 범위를 정합니다. `=` 뒤에는 값을 보내지 않았을 때 사용할 기본값을 적습니다.
- `le=40`이 없으면 `size=1000000` 같은 요청으로 상품을 한꺼번에 많이 읽을 수 있습니다.

```python
"SELECT * FROM products ORDER BY product_number LIMIT ? OFFSET ?"
```

- `ORDER BY`로 순서를 정합니다. 순서가 정해져 있지 않으면 쪽을 넘길 때 같은 상품이 다시 나오거나 일부 상품이 빠질 수 있습니다.
- 순서를 정해도 쪽을 넘기는 사이에 앞쪽의 글이 삭제되거나 새 글이 추가되면 한 건이 빠지거나 다시 나올 수 있습니다. 이를 줄이는 방법은 맨 아래 참고자료에 있습니다.

응답에는 상품 목록과 함께 화면에 쪽 번호를 표시하는 데 필요한 값을 담습니다.

| 필드 | 뜻 | `/products?page=2`의 값 |
|---|---|---|
| `items` | 요청한 쪽의 상품 | 9번~16번 상품 |
| `page`, `size` | 현재 쪽 번호, 한 쪽의 항목 수 | 2, 8 |
| `total` | 전체 상품 수 | 60 |
| `total_pages` | 전체 쪽수. `total / size`를 올림한 값 | 8 |

`ShopConnectionDep`은 실습 01의 `ConnectionDep`처럼 요청마다 `shop.db`에 연결합니다.

게시판 목록 `/posts`도 같은 방법으로 나눕니다. 목록에는 본문의 앞 40자만 담습니다. 본문 전체는 `/posts/{post_number}`로 글 하나를 요청할 때 보냅니다.

### 예시 실행하기

서버를 켠 채로 `requests.http`의 요청을 보냅니다.

- [ ] 상품 목록 둘째 쪽을 요청해 `image_url`을 찾고, 상품 사진 요청의 주소를 `image_url` 값으로 바꾸어 사진 확인하기. 1단계에서 9번의 이름을 수정했다면 수정한 이름이 나옵니다.

```text
GET /products?page=2&size=8
200 OK
{"items": [{"product_number": 9, "name": "홈 오피스 의자, 베이지", "category": "의자",
            "image_url": "/images/B082BLFMRC.jpg"}, ...],
 "page": 2, "size": 8, "total": 60, "total_pages": 8}
```

- [ ] `/products?page=1&size=20`을 보내 한 쪽에 상품이 20개 나오고 `total_pages`가 3으로 바뀌었는지 확인하기
- [ ] `/products?page=0`과 `/products?size=1000`은 422 응답을 받는지 확인하기. `/products?page=100`은 200 응답을 받고 `items`가 빈 목록인지 확인하기
- [ ] 후기 게시판 요청에서 `page`를 바꾸어 보내고, `total`과 `total_pages`는 그대로인지 확인하기
- [ ] 후기 상세를 요청하고, 목록에서 앞 40자만 보이던 본문이 전부 나오는지 확인하기

### 직접 하기

의자, 소파, 조명, 화분처럼 한 분류의 상품만 보내는 엔드포인트를 만듭니다. 함수 `read_category_products`를 채우고 앱에 등록합니다.

- [ ] TODO 2: `routers/categories.py`에 데코레이터를 적고 한 분류의 상품을 한 쪽만 읽기. SQL에서 `WHERE category = ?`를 `ORDER BY` 앞에 써서 분류를 거릅니다. 상품이 없는 분류에는 빈 목록으로 응답합니다.
- [ ] TODO 3: 해당 분류의 상품 수로 `total`과 `total_pages` 계산하기
- [ ] 서버를 다시 켜고 `/categories/의자/products`를 요청해 아직 404 응답을 받는지 확인하기. `categories`의 `router`를 앱에 등록하지 않았기 때문입니다.
- [ ] TODO 4: `main.py`에 `categories`의 `router` 등록하기
- [ ] 서버를 다시 켜고 `/categories/의자/products`를 요청해 의자만 나오는지 확인하기. `total`은 15, `total_pages`는 2인지 확인합니다.

<details>
<summary><b>참고자료: 인스타그램처럼 이어지는 목록</b> (눌러서 펼치기)</summary>

쪽 번호를 누르는 대신 화면을 아래로 내리면 목록이 이어지는 화면에는 커서 방식을 많이 사용합니다. 커서 방식에서는 건너뛸 개수 대신 마지막으로 본 글의 번호처럼 기준이 되는 값을 보냅니다. 새 글이 올라와도 이미 본 글이 다시 나오는 일을 줄일 수 있고, 목록 뒤쪽도 빠르게 읽을 수 있습니다. 대신 원하는 쪽 번호로 바로 이동할 수 없습니다.

</details>
