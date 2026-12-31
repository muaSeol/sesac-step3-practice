"""3단계: 상담 그래프의 모델 호출을 LiteLLM 게이트웨이로 보냅니다.

배우는 것: 코드를 고치지 않고 설정 파일에서 모델을 바꾸는 방법, 모델이 실패할 때 예비 모델로 답하는 방법
직접 하기: 설정 파일에 예비 모델 정하기(litellm_config.yaml 의 TODO 3)

실행: 게이트웨이를 켠 뒤, 다른 터미널에서 uv run python 03_gateway.py
"""

from bookstore_graph import build_graph, get_classifier, read_key
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from pydantic import SecretStr


# ---------- 설명: LLM 게이트웨이 ----------
# LLM 게이트웨이: 앱과 모델 회사 사이에서 모델 호출을 대신 보내는 서버입니다. LiteLLM 은 이 서버를 만드는 도구입니다
# 모델 별칭: 앱이 모델 이름 대신 쓰는 이름입니다. 여기서는 chat 이고, 실제 모델은 litellm_config.yaml 에서 정합니다
# 모델 회사의 API 키도 게이트웨이만 씁니다. 앱은 게이트웨이 키(LITELLM_MASTER_KEY)만 보냅니다
def get_gateway_llm() -> ChatOpenAI:
    """게이트웨이에 요청하는 객체를 만듭니다. LiteLLM 은 OpenAI 와 같은 형식의 요청을 받습니다."""
    return ChatOpenAI(
        model="chat",  # 모델 별칭
        base_url="http://127.0.0.1:4000/v1",  # 내 컴퓨터에서 켠 게이트웨이의 주소
        api_key=SecretStr(read_key("LITELLM_MASTER_KEY")),
        timeout=60,
        max_retries=0,
        include_response_headers=True,  # 응답 헤더도 받습니다. 실제로 답한 모델과 비용이 들어 있습니다
    )


# ---------- 예시 1: 실제로 답한 모델과 비용 ----------
def show_model(llm: ChatOpenAI) -> None:
    """모델에 한 번 요청하고, 게이트웨이가 응답 헤더에 적은 값을 출력합니다."""
    answer = llm.invoke("한 문장으로 인사해 줘")
    headers = answer.response_metadata["headers"]
    print("답:", answer.text)
    print("실제 모델:", headers["x-litellm-model-name"])
    print(f"비용: {float(headers['x-litellm-response-cost']):.7f}달러")
    print("예비 모델로 넘어간 횟수:", headers["x-litellm-attempted-fallbacks"])


# ---------- 예시 2: 상담 그래프에 넣기 ----------
def ask_bookstore(llm: ChatOpenAI) -> None:
    """답 모델 자리에 게이트웨이를 쓰는 모델을 넣어 그래프를 실행합니다."""
    graph = build_graph(get_classifier(), llm)
    result = graph.invoke({"messages": [HumanMessage("소설 추천해 줘")]})
    print("상담의 답:", result["messages"][-1].text)


if __name__ == "__main__":
    llm = get_gateway_llm()
    show_model(llm)
    ask_bookstore(llm)
