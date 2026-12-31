"""1단계: 온라인 서점의 상담 그래프를 Langfuse 에 연결합니다.

배우는 것: 질문 하나가 Trace 하나로 남고, 그 안에 노드마다 입력, 출력, 걸린 시간이 남는 것
직접 하기: 기록에 고객 번호와 대화 번호 남기기(TODO 1)

실행: uv run python 01_first_trace.py
"""

from typing import Any

from bookstore_graph import CUSTOMER_NUMBER, build_graph, get_classifier, get_langfuse, get_llm
from langchain_core.messages import HumanMessage
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

# ---------- 설명: Trace 와 Span ----------
# Trace: 질문 하나를 처리한 전체 기록입니다
# Span: Trace 안의 구간 하나입니다. 언제 시작해 얼마나 걸렸는지, 무엇을 받아 무엇을 돌려줬는지 남습니다
# Langfuse: 이 기록을 받아 저장하고 화면으로 보여 주는 도구입니다. 기록은 OpenTelemetry 라는 공통 표준에 맞춰 보냅니다


# ---------- 예시 1: 연결 확인 ----------
def check_connection(langfuse: Langfuse) -> None:
    """.env 의 키로 Langfuse 에 접속되는지 확인합니다."""
    langfuse.auth_check()  # 키가 틀리면 여기서 UnauthorizedError 가 나고 멈춥니다
    print("연결됨")


# ---------- 설명: 콜백 ----------
# 콜백: 그래프가 노드나 모델을 시작하고 끝낼 때마다 호출하는 코드입니다
# CallbackHandler: 호출될 때마다 기록을 만들어 Langfuse 에 보내는 콜백입니다. 그래프의 코드는 고치지 않습니다
# 그래프를 실행할 때 config 의 callbacks 에 넣습니다. 예: graph.invoke(입력, {"callbacks": [CallbackHandler()]})


# ---------- 직접 하기: 고객 번호와 대화 번호 남기기 ----------
def make_config(customer_number: int, conversation_id: str) -> dict[str, Any]:
    """그래프를 실행할 때 쓸 설정을 만듭니다. 질문마다 새로 만듭니다."""
    return {
        "callbacks": [CallbackHandler()],
        # TODO 1: 기록을 고객마다, 대화마다 모아 볼 수 있게 "metadata" 에 두 값을 넣습니다. 형식: "metadata": {이름: 값, 이름: 값},
        # Langfuse 가 읽는 이름 두 개는 docs/1_first_trace.md 03절의 표에 있습니다. 값은 글자(str)로 넣습니다
    }


# ---------- 예시 2: 질문하고 기록의 주소 보기 ----------
def ask(graph: Any, langfuse: Langfuse, question: str, conversation_id: str) -> None:
    """그래프에 질문을 보내고, 답과 Langfuse 기록의 주소를 출력합니다."""
    config = make_config(CUSTOMER_NUMBER, conversation_id)
    result = graph.invoke({"messages": [HumanMessage(question)]}, config)
    print(f"\n질문: {question}\n답: {result['messages'][-1].text}")
    trace_id = config["callbacks"][0].last_trace_id  # 콜백이 방금 남긴 기록의 번호
    print("기록:", langfuse.get_trace_url(trace_id=trace_id))  # 기록 번호로 Langfuse 화면의 주소를 만듭니다


if __name__ == "__main__":
    langfuse = get_langfuse()
    check_connection(langfuse)
    graph = build_graph(get_classifier(), get_llm())  # 모델과 그래프는 한 번만 만듭니다
    ask(graph, langfuse, "주문한 책 언제 와요?", "first")
    ask(graph, langfuse, "소설 추천해 줘", "first")
    langfuse.flush()  # 기록은 모아서 보냅니다. 프로그램이 끝나기 전에 남은 기록을 모두 보냅니다
