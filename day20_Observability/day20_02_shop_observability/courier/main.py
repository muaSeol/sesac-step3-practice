"""택배사 서버입니다. 쇼핑몰이 배송 상태를 묻는 외부 서버의 역할을 합니다. 수업용으로 정해 둔 상태를 돌려줍니다.

실행: compose.yaml 의 courier 컨테이너가 실행합니다
"""

import asyncio
import os
import random
from datetime import date, timedelta
from typing import Annotated, Any

from fastapi import FastAPI, HTTPException, Query

DELAY = float(os.getenv("COURIER_DELAY", "0"))  # 응답하기 전에 기다리는 시간(초). 느린 서버를 만들 때 늘립니다
FAIL_RATE = float(os.getenv("COURIER_FAIL_RATE", "0"))  # 실패할 확률. 0.3 이면 열 번에 세 번쯤 503 으로 답합니다
STEPS = ("상품 준비 중", "배송 중", "배송 완료")

app = FastAPI(title="택배사")


# list[int] 와 Query(): 주소에 같은 이름을 여러 번 적으면 목록 하나로 받습니다
# 요청 예: GET /deliveries?order_number=3&order_number=5
# 응답 예: [{"order_number": 3, "status": "상품 준비 중", "arrival_date": "2027-01-06"}, ...]
@app.get("/deliveries")
async def read_deliveries(order_number: Annotated[list[int], Query()]) -> list[dict[str, Any]]:
    """주문마다 배송 상태와 도착 날짜를 돌려줍니다. 상태는 주문 번호로 정합니다."""
    await asyncio.sleep(DELAY)
    if random.random() < FAIL_RATE:
        raise HTTPException(status_code=503, detail="택배사 서버가 응답하지 못했습니다.")
    return [
        {
            "order_number": number,
            "status": STEPS[number % 3],
            "arrival_date": str(date.today() + timedelta(days=2 - number % 3)),
        }
        for number in order_number
    ]
