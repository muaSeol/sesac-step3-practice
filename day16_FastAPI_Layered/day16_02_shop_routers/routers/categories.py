"""분류 APIRouter 입니다. /categories 로 시작하는 주소를 맡습니다."""

import math
from typing import Annotated

from fastapi import APIRouter, Query

from deps import ShopConnectionDep
from schemas import ProductPage, to_product

router = APIRouter(prefix="/categories", tags=["분류"])


# ---------- 직접 하기: 한 분류의 상품 목록 ----------
# TODO 2: GET /categories/의자/products 처럼 분류 이름이 든 요청을 받는 데코레이터를 적습니다. prefix 가 붙이는 /categories 는 빼고 적습니다
def read_category_products(
    category: str,
    connection: ShopConnectionDep,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
    size: Annotated[int, Query(ge=1, le=40)] = 8,
) -> ProductPage:
    """한 분류의 상품을 한 쪽만 돌려줍니다."""
    # TODO 2: products.py 의 read_products 처럼 분류가 같은 상품을 한 쪽만 읽습니다
    # SQL: SELECT * FROM products WHERE category = ? ORDER BY product_number LIMIT ? OFFSET ?
    # TODO 3: total 과 total_pages 를 그 분류의 상품 수로 계산해 ProductPage 로 답합니다
    # SQL: SELECT COUNT(*) AS total FROM products WHERE category = ?
    pass
