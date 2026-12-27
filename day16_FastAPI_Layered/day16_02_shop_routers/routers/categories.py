"""분류 APIRouter 입니다. /categories 로 시작하는 주소를 맡습니다."""

import math
from typing import Annotated

from fastapi import APIRouter, Query

from deps import ShopConnectionDep
from schemas import ProductPage, to_product

# ---------- 직접 하기: APIRouter 선언 ----------
# TODO 2: 분류 엔드포인트를 묶을 APIRouter 를 만듭니다. 주소 앞에 /categories 를 붙이고, /docs 에는 "분류" 로 묶어 보여 줍니다
router = ...


# ---------- 직접 하기: 한 분류의 상품 목록 ----------
# TODO 2: GET /categories/의자/products 처럼 분류 이름이 든 요청을 받는 데코레이터를 적습니다. prefix 가 붙이는 /categories 는 빼고 적습니다
def read_category_products(
    category: str,
    connection: ShopConnectionDep,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
    size: Annotated[int, Query(ge=1, le=40)] = 8,
) -> ProductPage:
    """한 분류의 상품을 한 쪽만 돌려줍니다."""
    total = connection.execute("SELECT COUNT(*) AS total FROM products WHERE category = ?", (category,)).fetchone()["total"]

    rows = connection.execute(
        "SELECT * FROM products WHERE category = ? ORDER BY product_number LIMIT ? OFFSET ?",
        (category, size, (page - 1) * size),
    ).fetchall()

    items = [to_product(row) for row in rows]
    return ProductPage(items=items, page=page, size=size, total=total, total_pages=math.ceil(total / size))
