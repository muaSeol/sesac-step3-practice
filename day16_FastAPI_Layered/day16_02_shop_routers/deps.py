"""여러 APIRouter 가 함께 쓰는 의존성입니다. DB 연결, 로그인한 회원 확인, 관리자 확인을 둡니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated, Any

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


def get_user(connection: ShopConnectionDep, x_api_key: Annotated[str | None, Header()] = None) -> dict[str, Any]:
    """요청 헤더 X-API-Key 의 키로 회원을 찾습니다. 키가 없거나 틀리거나, 발급한 지 1시간이 지났으면 401 로 답합니다."""
    user = connection.execute(
        """SELECT users.* FROM login_keys JOIN users ON users.user_number = login_keys.user_number
        WHERE login_keys.api_key = ? AND login_keys.created_at > datetime('now', '-1 hour')""",
        (x_api_key,),
    ).fetchone()
    if user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    return user


# UserDep: 인자의 형식으로 적은 엔드포인트는 로그인한 회원만 쓸 수 있습니다
UserDep = Annotated[dict[str, Any], Depends(get_user)]


# 401: 누가 보낸 요청인지 확인할 수 없을 때의 상태 코드입니다
# 403: 누구인지는 확인했지만 그 일을 할 권한이 없을 때의 상태 코드입니다
def require_admin(user: UserDep) -> None:
    """로그인한 회원의 역할이 admin 이 아니면 403 으로 답합니다."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="관리자만 쓸 수 있습니다.")
