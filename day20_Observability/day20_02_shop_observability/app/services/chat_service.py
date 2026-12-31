"""서비스 계층: 상담입니다. 상담 그래프에 질문을 보내고 답을 받습니다. 질문마다 Langfuse 에 기록을 남깁니다.

answer: 답을 다 만든 뒤 한 번에 돌려줍니다(POST /chat)
stream: 답을 만드는 대로 이벤트로 돌려줍니다(POST /chat/stream)
"""

import logging
import re
from collections.abc import AsyncIterator
from typing import Any

import httpx
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

from app.agents.shop_graph import Graph, ShopContext
from app.db.connection import Pool

logger = logging.getLogger(__name__)

ANSWER_NODES = ("write_answer", "connect_staff")  # 고객에게 보낼 답을 만드는 노드
STATUS_TEXT = {  # 질문 분류가 끝났을 때, 질문 유형마다 보여 줄 안내
    "상품 추천": "상품을 찾고 있습니다",
    "주문 문의": "주문을 확인하고 있습니다",
    "상담원 연결": "상담원에게 연결하고 있습니다",
}
NEXT_STATUS_TEXT = {  # 노드가 끝났을 때, 다음에 할 일을 알리는 안내
    "find_products": "답을 쓰고 있습니다",
    "find_orders": "배송 상태를 확인하고 있습니다",
    "check_delivery": "답을 쓰고 있습니다",
}


# ---------- 상담을 Langfuse 에 기록하기 ----------
def make_handler() -> CallbackHandler:
    """상담 하나를 기록할 콜백을 만듭니다. 질문마다 새로 만듭니다."""
    handler = CallbackHandler()
    # 콜백을 노드와 같은 곳에서 차례로 실행합니다. 그래야 async def 노드 안에서 그 노드의 기록을 고칠 수 있습니다
    handler.run_inline = True
    return handler


def make_config(user_number: int, conversation_id: str, handler: CallbackHandler) -> RunnableConfig:
    """그래프를 실행할 설정을 만듭니다. 회원 번호를 대화 번호 앞에 붙여 다른 회원의 대화와 구분합니다."""
    thread_id = f"{user_number}-{conversation_id}"
    return {
        "configurable": {"thread_id": thread_id},
        "callbacks": [handler],
        # 회원마다, 대화마다 모아 볼 때 쓰는 값
        "metadata": {"langfuse_user_id": str(user_number), "langfuse_session_id": thread_id},
    }


# ---------- 추천한 상품을 코드로 채점하기 ----------
# 점수는 기록에 붙어, Langfuse 화면에서 0점인 상담만 골라 볼 수 있습니다
def score_products(langfuse: Langfuse, handler: CallbackHandler, found: str, answer: str) -> None:
    """답에 나온 상품 번호가 모두 찾은 목록에 있고 재고가 있으면 1점, 아니면 0점을 남깁니다. 번호가 없는 답은 채점하지 않습니다."""
    # re.findall(형식, 글): 형식에 맞는 부분을 모두 찾아 괄호 안의 값만 돌려줍니다. \d+ 는 이어진 숫자입니다
    # re.MULTILINE: ^ 와 $ 를 글 전체가 아니라 줄마다 처음과 끝으로 봅니다
    stocks = dict(re.findall(r"^(\d+)번 .*: 재고 (\d+)개$", found, flags=re.MULTILINE))
    numbers = re.findall(r"(\d+)번", answer)
    if numbers and handler.last_trace_id:
        passed = all(int(stocks.get(number, 0)) > 0 for number in numbers)
        langfuse.create_score(trace_id=handler.last_trace_id, name="추천한 상품의 재고", value=int(passed))


# ---------- 답을 한 번에 돌려주기 ----------
async def answer(
    graph: Graph,
    langfuse: Langfuse,
    pool: Pool,
    courier: httpx.AsyncClient,
    user_number: int,
    conversation_id: str,
    question: str,
) -> dict[str, Any]:
    """그래프를 끝까지 실행하고 답과 질문 유형, 찾은 내용, 거쳐 간 노드, 기록의 번호를 돌려줍니다."""
    logger.info("상담 그래프에 질문을 보냅니다")
    handler = make_handler()
    nodes: list[str] = []
    result: dict[str, Any] = {}
    events: AsyncIterator[Any] = graph.astream(
        {"messages": [HumanMessage(question)]},
        make_config(user_number, conversation_id, handler),
        context=ShopContext(pool=pool, courier=courier, langfuse=langfuse, user_number=user_number),
        stream_mode="updates",
    )
    async for step in events:
        for node, value in step.items():  # 노드가 끝날 때마다 {노드 이름: 노드가 돌려준 값} 이 옵니다
            nodes.append(node)
            result |= value
    text = result["messages"][-1].text
    if result["question_type"] == "상품 추천":
        score_products(langfuse, handler, result["found"], text)
    return {
        "answer": text,
        "question_type": result["question_type"],
        "found": result["found"],
        "nodes": nodes,
        "trace_id": handler.last_trace_id or "",
    }


# ---------- 설명: 그래프의 스트림 모드 ----------
# astream: 그래프를 실행하면서 나오는 값을 차례로 돌려주는 함수입니다. async for 로 하나씩 받습니다
# "updates":  노드가 끝날 때마다 {노드 이름: 노드가 돌려준 값} 이 옵니다
# "messages": 노드가 글을 만들 때마다 (메시지, 정보) 가 옵니다. 정보의 langgraph_node 에 노드 이름이 있습니다
# 둘을 함께 쓰면 (모드 이름, 값) 이 옵니다


# ---------- 답을 만드는 대로 돌려주기 ----------
# 돌려주는 값의 예: ("status", {"text": "상품을 찾고 있습니다"}) → ("status", {"text": "답을 쓰고 있습니다"}) → ("token", {"text": "3번"}) → ... → ("done", {"question_type": "상품 추천"})
async def stream(
    graph: Graph,
    langfuse: Langfuse,
    pool: Pool,
    courier: httpx.AsyncClient,
    user_number: int,
    conversation_id: str,
    question: str,
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """그래프를 실행하며 (이벤트 이름, 내용) 을 차례로 돌려줍니다."""
    logger.info("상담 그래프의 스트림을 시작합니다")
    handler = make_handler()
    question_type, found, text = "", "", ""
    events: AsyncIterator[Any] = graph.astream(
        {"messages": [HumanMessage(question)]},
        make_config(user_number, conversation_id, handler),
        context=ShopContext(pool=pool, courier=courier, langfuse=langfuse, user_number=user_number),
        stream_mode=["messages", "updates"],
    )
    async for mode, value in events:
        if mode == "updates":
            node = list(value)[0]  # 방금 끝난 노드의 이름
            if node == "classify_question":  # 질문 유형이 정해져, 다음에 할 일을 알 수 있습니다
                question_type = value[node]["question_type"]
                yield "status", {"text": STATUS_TEXT[question_type]}
            if node in NEXT_STATUS_TEXT:
                found = value[node]["found"]
                yield "status", {"text": NEXT_STATUS_TEXT[node]}
        if mode == "messages":
            message, info = value
            # 답을 쓰는 노드의 글만 보냅니다. 질문 유형을 고르는 노드의 글은 보내지 않습니다
            if info["langgraph_node"] in ANSWER_NODES and message.text:
                text += message.text
                yield "token", {"text": message.text}
    if question_type == "상품 추천":
        score_products(langfuse, handler, found, text)
    yield "done", {"question_type": question_type}
