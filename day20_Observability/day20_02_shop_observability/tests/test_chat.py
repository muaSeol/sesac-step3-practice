"""상담 API 의 테스트입니다. 답은 conftest.py 의 Mock 모델이 합니다."""

import json
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.deps import get_courier
from app.main import app


# ---------- 질문 유형 ----------
# ids: 테스트 결과에 보일 이름입니다. 한글 입력은 결과에서 읽기 어려워 이름을 따로 적습니다
@pytest.mark.parametrize(
    ("question", "question_type"),
    [("의자를 추천해 줘", "상품 추천"), ("내 주문을 보여 줘", "주문 문의"), ("상담원을 연결해 줘", "상담원 연결")],
    ids=["recommend", "order", "staff"],
)
def test_question_type(client: TestClient, hong: dict[str, str], question: str, question_type: str) -> None:
    """질문 유형마다 200 으로 답하고, 그 유형으로 분류했는지 봅니다."""
    response = client.post("/chat", json={"question": question, "conversation_id": "test"}, headers=hong)
    assert response.status_code == 200
    assert response.json()["question_type"] == question_type


# ---------- SSE 이벤트의 순서 ----------
def read_events(client: TestClient, headers: dict[str, str], question: str) -> list[tuple[str, dict[str, Any]]]:
    """실시간 상담에 질문을 보내고, 받은 이벤트를 (이벤트 이름, 내용) 의 리스트로 돌려줍니다."""
    text = client.post("/chat/stream", json={"question": question, "conversation_id": "test"}, headers=headers).text
    names = [line.removeprefix("event: ") for line in text.splitlines() if line.startswith("event: ")]
    contents = [json.loads(line.removeprefix("data: ")) for line in text.splitlines() if line.startswith("data: ")]
    return list(zip(names, contents, strict=True))


def test_stream_order(client: TestClient, hong: dict[str, str]) -> None:
    """status 두 개, token 여러 개, done 하나가 차례로 옵니다."""
    names = [name for name, _ in read_events(client, hong, "의자를 추천해 줘")]
    assert names[:2] == ["status", "status"]
    assert set(names[2:-1]) == {"token"}
    assert names[-1] == "done"


# ---------- 질문 유형마다 고객이 보는 안내 ----------
@pytest.mark.parametrize(
    ("question", "status_texts"),
    [
        ("의자를 추천해 줘", ["상품을 찾고 있습니다", "답을 쓰고 있습니다"]),
        ("내 주문을 보여 줘", ["주문을 확인하고 있습니다", "배송 상태를 확인하고 있습니다", "답을 쓰고 있습니다"]),
        ("상담원을 연결해 줘", ["상담원에게 연결하고 있습니다"]),
    ],
    ids=["recommend", "order", "staff"],
)
def test_status_texts(client: TestClient, hong: dict[str, str], question: str, status_texts: list[str]) -> None:
    """고객이 답을 기다리는 동안 보는 안내를 확인합니다."""
    events = read_events(client, hong, question)
    assert [content["text"] for name, content in events if name == "status"] == status_texts


# ---------- 배송 조회 ----------
def ask_about_order(client: TestClient, headers: dict[str, str]) -> dict[str, Any]:
    """상품을 하나 주문한 뒤 주문을 물어보고, 상담의 응답을 돌려줍니다."""
    client.post("/orders", json={"product_number": 1, "quantity": 1}, headers=headers)
    return client.post(
        "/chat", json={"question": "내 주문 언제 와요?", "conversation_id": "test"}, headers=headers
    ).json()


def test_delivery(client: TestClient, hong: dict[str, str]) -> None:
    """주문을 물으면 택배사에서 받은 배송 상태를 찾은 내용에 더합니다."""
    result = ask_about_order(client, hong)
    assert result["nodes"] == ["classify_question", "find_orders", "check_delivery", "write_answer"]
    assert "배송 중, 도착 날짜 2027-01-06" in result["found"]


def test_courier_error(client: TestClient, hong: dict[str, str]) -> None:
    """택배사 서버가 503 으로 답해도 상담은 200 으로 답합니다."""
    broken = httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(503)), base_url="http://courier"
    )
    app.dependency_overrides[get_courier] = lambda: broken
    with TestClient(app, headers=dict(client.headers)) as broken_client:  # 앱을 다시 켜 바꾼 택배사를 쓰게 합니다
        result = ask_about_order(broken_client, hong)
    assert "배송 상태를 확인하지 못했습니다" in result["found"]
    assert result["answer"] == "정해 둔 답입니다."
