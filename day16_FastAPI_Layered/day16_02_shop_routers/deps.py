"""여러 APIRouter 가 함께 쓰는 의존성입니다. DB 연결과 관리자 확인을 둡니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, HTTPException

from db import open_connection


def get_shop_connection() -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고, 요청이 끝나면 닫습니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


# ShopConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 get_shop_connection 을 실행해 DB 연결을 넣어 줍니다
ShopConnectionDep = Annotated[sqlite3.Connection, Depends(get_shop_connection)]


def require_admin(connection: ShopConnectionDep, x_admin_key: Annotated[str | None, Header()] = None) -> None:
    """요청 헤더 X-Admin-Key 의 값이 관리자 키가 아니면 401 로 답합니다."""
    admin = connection.execute("SELECT * FROM admins WHERE admin_key = ?", (x_admin_key,)).fetchone()
    if admin is None:
        raise HTTPException(status_code=401, detail="X-Admin-Key 헤더의 관리자 키가 없거나 틀립니다.")
