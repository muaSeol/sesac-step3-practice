"""2단계: 노드 안에서 한 일을 Span 으로 남기고, 느린 답의 원인 구간을 찾습니다.

배우는 것: 콜백이 남기지 않는 구간을 직접 기록하는 방법, Span 의 시간으로 원인을 찾는 방법
직접 하기: 택배사에 묻는 구간을 Span 으로 남기기(TODO 2)

실행: uv run python 02_spans.py
"""

import time
from functools import partial
from typing import Any

from bookstore_graph import ask_courier, build_graph, get_classifier, get_langfuse, get_llm, read_rows
from langchain_core.messages import HumanMessage
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

SLOW_SECONDS = 5  # 택배사 서버가 느릴 때 더 기다리는 시간

# ---------- 설명: 직접 만드는 Span ----------
# 콜백은 노드와 모델 호출을 기록합니다. 노드 안에서 외부 서버에 요청한 시간은 따로 나오지 않습니다
# with langfuse.start_as_current_observation(name=이름, as_type="span", input=받은 값) as span:
#   with 안에서 실행한 코드가 Span 하나로 남습니다. 노드 안에서 만들면 그 노드의 기록 아래에 들어갑니다
# as_type="span": 모델 호출이 아닌 일반 구간이라는 뜻입니다
# span.update(output=결과, metadata={이름: 값}): Span 에 결과와 찾을 때 쓸 값을 더합니다


# ---------- 예시 1: 책을 찾는 구간 ----------
def count_books(langfuse: Langfuse, category: str) -> int:
    """분야에 맞는 책의 수를 세고, 그 구간을 Span 으로 남깁니다."""
    with langfuse.start_as_current_observation(name="책 세기", as_type="span", input=category) as span:
        rows = read_rows("SELECT title FROM books WHERE category = ?", (category,))
        span.update(output=len(rows), metadata={"category": category})
    return len(rows)


# ---------- 직접 하기: 택배사에 묻는 구간 ----------
def ask_courier_with_span(langfuse: Langfuse, extra_seconds: int, order_number: int) -> str:
    """택배사에 배송 상태를 묻고, 그 구간을 Span 으로 남깁니다."""
    # TODO 2: 아래 두 줄을 with 안에 넣어 Span 으로 남깁니다. 예시 1 의 순서와 같습니다
    # 이름은 "택배사 조회", input 은 order_number 입니다
    # span.update 의 output 에는 status 를, metadata 에는 {"order_number": order_number} 를 넣습니다
    time.sleep(extra_seconds)
    status = ask_courier(order_number)
    return status


# ---------- 예시 2: 평소와 느릴 때 비교하기 ----------
def ask(graph: Any, langfuse: Langfuse, title: str) -> None:
    """같은 질문을 보내고, 걸린 시간과 기록의 주소를 출력합니다."""
    handler = CallbackHandler()
    # langfuse_trace_name: 기록 목록에 보일 이름입니다
    config = {"callbacks": [handler], "metadata": {"langfuse_trace_name": title, "langfuse_session_id": "spans"}}
    start = time.perf_counter()
    graph.invoke({"messages": [HumanMessage("주문한 책 언제 와요?")]}, config)
    print(f"{title}: {time.perf_counter() - start:.1f}초", langfuse.get_trace_url(trace_id=handler.last_trace_id))


if __name__ == "__main__":
    langfuse = get_langfuse()
    print("소설:", count_books(langfuse, "소설"), "권")
    classifier, llm = get_classifier(), get_llm()
    # partial(함수, 값): 앞의 인자를 미리 채운 함수를 만듭니다. 그래프는 주문 번호만 넣어 호출합니다
    normal_graph = build_graph(classifier, llm, partial(ask_courier_with_span, langfuse, 0))
    slow_graph = build_graph(classifier, llm, partial(ask_courier_with_span, langfuse, SLOW_SECONDS))
    ask(normal_graph, langfuse, "평소")
    ask(slow_graph, langfuse, "택배사가 느릴 때")
    langfuse.flush()
