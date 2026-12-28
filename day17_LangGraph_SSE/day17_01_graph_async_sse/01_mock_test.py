"""1단계: Mock 모델로 상담 그래프(bookstore_graph.py)를 테스트합니다. 진짜 모델을 호출하지 않아 키와 비용이 필요 없습니다.

배우는 것: 그래프가 맞는 노드로 가는지, 모델에 무엇을 보내는지, 모델이 오류를 내면 무엇을 답하는지 확인하는 방법
직접 하기: 책 추천의 경로(TODO 1), 재고가 없는 책(TODO 2), 답 모델의 오류(TODO 3)를 확인하는 테스트 쓰기

예시 보기:   uv run python 01_mock_test.py
테스트 실행: uv run pytest 01_mock_test.py -v
"""

from typing import Any

from bookstore_graph import QUESTION_TYPE, SORRY_MESSAGE, STAFF_MESSAGE, build_graph
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_typesafe import ChoiceAnswer, ClassifierResponse

# ---------- 설명: Mock 모델 ----------
# Mock 모델: 정해진 답만 하는 가짜 채팅 모델입니다. 테스트할 때 진짜 모델 자리에 넣습니다
# 상담 그래프는 모델을 두 곳에서 씁니다. 질문 유형을 고르는 분류기(Jev)와, 답을 쓰는 답 모델(Solar)입니다
# FakeListChatModel(responses=[답, ...]): 적어 둔 답을 차례로 돌려주는 Mock 모델입니다
# RunnableLambda(함수): 함수를 모델처럼 invoke 로 호출할 수 있게 합니다


# ========== 1. 정해 둔 답을 하는 Mock 모델 ==========

# ---------- 예시 1: 정해 둔 답 ----------
def show_fixed_answer() -> None:
    """같은 질문을 두 번 보냅니다. 질문과 상관없이 정해 둔 답이 차례로 나옵니다."""
    llm = FakeListChatModel(responses=["첫 번째 답입니다.", "두 번째 답입니다."])
    print(llm.invoke("주문한 책 언제 와요?").text)
    print(llm.invoke("주문한 책 언제 와요?").text)


# ---------- 예시 2: 정해 둔 답을 나눠 보내기 ----------
def show_streaming_answer() -> None:
    """stream 으로 호출하면 답을 한 글자씩 나눠 보냅니다. 글이 이어서 나오는 화면을 비용 없이 확인할 때 씁니다."""
    llm = FakeListChatModel(responses=["31일에 도착합니다."])
    print(" / ".join(chunk.text for chunk in llm.stream("주문한 책 언제 와요?")))


# ---------- 예시 3: 정해 둔 질문 유형 ----------
def fake_classifier(question_type: str) -> Runnable:
    """무엇을 물어도 정해 둔 질문 유형을 고르는 가짜 분류기입니다. Jev 와 같은 형식으로 답합니다."""
    answer = ChoiceAnswer(type="choice", choice=question_type, probabilities={question_type: 1.0}, confidence=1.0)
    return RunnableLambda(lambda request: ClassifierResponse(model="mock", answers={"question_type": answer}))


def show_fake_classifier() -> None:
    """책을 추천해 달라고 해도 정해 둔 "배송 문의" 를 고릅니다."""
    result = fake_classifier("배송 문의").invoke({"state": "소설 추천해 줘", "questions": QUESTION_TYPE})
    print(result.choices["question_type"].choice)


# ---------- 설명: pytest ----------
# pytest: 이름이 test_ 로 시작하는 함수를 찾아 실행하고, 통과와 실패를 알려 주는 테스트 도구입니다
# assert 조건: 조건이 맞으면 다음 줄로 가고, 틀리면 그 테스트가 실패합니다
def run_graph(classifier: Runnable, llm: Runnable) -> tuple[list[str], str]:
    """그래프를 실행하고, 지난 노드의 이름과 고객이 받는 답을 돌려줍니다."""
    graph = build_graph(classifier, llm)  # 테스트마다 다른 Mock 모델을 넣어 그래프를 새로 만듭니다. 서비스에서는 한 번만 만듭니다
    steps = list(graph.stream({"messages": [HumanMessage("테스트 질문")]}, stream_mode="updates"))
    visited = [name for step in steps for name in step]
    return visited, steps[-1][visited[-1]]["messages"][-1].text


# ---------- 예시 테스트: 맞는 노드로 가는지 ----------
# 1. Mock 모델이 고를 질문 유형과 답을 정해, 그래프를 실행합니다
# 2. 지난 노드와 받은 답이 예상한 값과 같은지 assert 로 확인합니다
def test_delivery_route() -> None:
    """배송 문의는 주문을 찾은 뒤 답을 씁니다."""
    visited, answer = run_graph(fake_classifier("배송 문의"), FakeListChatModel(responses=["31일에 도착합니다."]))
    assert visited == ["classify_question", "find_orders", "write_answer"]
    assert answer == "31일에 도착합니다."


# ---------- 직접 하기: 책 추천의 경로 ----------
def test_recommend_route() -> None:
    """책 추천은 책을 찾은 뒤 답을 씁니다."""
    # TODO 1: 질문 유형을 "책 추천" 으로, 답을 "겨울 여행을 추천합니다." 로 정해 그래프를 실행합니다
    # 지난 노드가 차례로 classify_question, find_books, write_answer 이고, 답이 정해 둔 답과 같은지 확인합니다
    # 함수: run_graph(분류기, 답 모델) → (["지난 노드의 이름", ...], "고객이 받는 답")
    assert False, "TODO 1: 테스트를 쓰고 이 줄을 지웁니다"


# ========== 2. 받은 글을 기록하는 Mock 모델 ==========

# ---------- 설명: 모델에 보낸 글 확인하기 ----------
# 답만 보면 모델에 무엇을 보냈는지 알 수 없습니다. 받은 글을 기록하는 Mock 모델을 넣으면 답 모델에 보낸 시스템 프롬프트를 볼 수 있습니다
# 다른 고객의 정보가 들어갔는지, 모델이 필요 없는 질문에 모델을 호출했는지 확인할 때 씁니다

# ---------- 예시 4: 받은 글 기록 ----------
def recording_llm(prompts: list[str]) -> Runnable:
    """받은 시스템 프롬프트를 prompts 에 모으고, 정해 둔 답을 하는 Mock 모델입니다."""

    def answer(messages: list) -> AIMessage:
        prompts.append(messages[0].text)
        return AIMessage("정해 둔 답입니다.")

    return RunnableLambda(answer)


def show_recorded_prompt() -> None:
    """배송 문의에서 답 모델이 받은 시스템 프롬프트를 출력합니다."""
    prompts: list[str] = []
    run_graph(fake_classifier("배송 문의"), recording_llm(prompts))
    print(prompts[0])


# ---------- 예시 테스트: 다른 고객의 주문과 필요 없는 모델 호출 ----------
def test_only_my_orders_in_prompt() -> None:
    """모델에 보낸 글에 질문한 고객의 주문은 있고 다른 고객의 주문은 없습니다."""
    prompts: list[str] = []
    run_graph(fake_classifier("배송 문의"), recording_llm(prompts))
    assert "쉽게 배우는 AI" in prompts[0]  # 질문한 1번 고객의 주문
    assert "데이터로 읽는 세상" not in prompts[0]  # 2번 고객의 주문


def test_staff_route_without_llm() -> None:
    """상담원 연결은 답 모델을 호출하지 않습니다."""
    prompts: list[str] = []
    visited, answer = run_graph(fake_classifier("상담원 연결"), recording_llm(prompts))
    assert visited == ["classify_question", "connect_staff"]
    assert answer == STAFF_MESSAGE
    assert prompts == []  # 받은 글이 없으면 호출하지 않은 것입니다


# ---------- 직접 하기: 재고가 없는 책 ----------
def test_no_sold_out_books_in_prompt() -> None:
    """재고가 없는 책은 모델에 보내지 않습니다. 보내면 살 수 없는 책을 추천할 수 있습니다."""
    # TODO 2: 질문 유형을 "책 추천" 으로 정하고, 받은 글을 기록하는 Mock 모델로 그래프를 실행합니다
    # 받은 글에 재고가 있는 "겨울 여행" 은 있고, 재고가 없는 "자바 첫걸음" 은 없는지 확인합니다
    # 함수: recording_llm(prompts) → 답 모델. 그래프를 실행하면 prompts 에 ["받은 시스템 프롬프트"] 가 모입니다
    assert False, "TODO 2: 테스트를 쓰고 이 줄을 지웁니다"


# ========== 3. 오류를 내는 Mock 모델 ==========

# ---------- 설명: 모델의 오류 ----------
# 서비스에서는 모델이 시간 안에 답하지 않거나, 사용량을 넘겨 오류를 낼 때가 있습니다
# 진짜 모델로는 이런 오류를 원할 때 만들 수 없습니다. 오류를 내는 Mock 모델을 넣으면 고객이 무엇을 받는지 언제든 확인할 수 있습니다

# ---------- 예시 5: 오류 내기 ----------
def broken_model() -> Runnable:
    """호출하면 시간 초과 오류를 내는 Mock 모델입니다. 분류기와 답 모델 자리에 모두 넣을 수 있습니다."""

    def fail(request: Any) -> None:
        raise TimeoutError("모델이 시간 안에 답하지 않았습니다")

    return RunnableLambda(fail)


def show_broken_model() -> None:
    """분류기가 오류를 낼 때 지난 노드와 고객이 받는 답을 출력합니다."""
    print(run_graph(broken_model(), FakeListChatModel(responses=["정해 둔 답입니다."])))


# ---------- 예시 테스트: 분류기의 오류 ----------
def test_classifier_error() -> None:
    """질문을 분류하지 못하면 상담원에게 연결합니다."""
    visited, answer = run_graph(broken_model(), FakeListChatModel(responses=["정해 둔 답입니다."]))
    assert visited == ["classify_question", "connect_staff"]
    assert answer == STAFF_MESSAGE


# ---------- 직접 하기: 답 모델의 오류 ----------
def test_answer_error() -> None:
    """답 모델이 오류를 내면 고객은 사과 문장을 받습니다."""
    # TODO 3: 질문 유형을 "배송 문의" 로 정하고, 답 모델 자리에 오류를 내는 Mock 모델을 넣어 그래프를 실행합니다
    # 지난 노드가 차례로 classify_question, find_orders, write_answer 이고, 답이 SORRY_MESSAGE 와 같은지 확인합니다
    # 함수: broken_model() → 호출하면 TimeoutError 를 내는 모델
    assert False, "TODO 3: 테스트를 쓰고 이 줄을 지웁니다"


if __name__ == "__main__":
    print("[예시 1] 정해 둔 답")
    show_fixed_answer()
    print("\n[예시 2] 정해 둔 답을 나눠 보내기")
    show_streaming_answer()
    print("\n[예시 3] 정해 둔 질문 유형")
    show_fake_classifier()
    print("\n[예시 4] 답 모델이 받은 글")
    show_recorded_prompt()
    print("\n[예시 5] 분류기가 오류를 낼 때")
    show_broken_model()
