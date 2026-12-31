# 1단계 질문마다 기록 남기기

코드 파일: `01_first_trace.py`. 기록할 그래프: `bookstore_graph.py`

이 단계를 마치면 상담 그래프가 질문 하나를 처리하면서 어느 노드를 지났고, 노드마다 무엇을 받아 무엇을 돌려줬으며, 얼마나 걸렸는지 화면에서 볼 수 있습니다.

## 01. Trace 와 Span

<img src="images/trace.webp" width="720" alt="질문 하나의 기록인 Trace 안에 classify_question, find_orders, write_answer 노드의 Span 이 차례로 있고, 모델을 호출한 구간은 노드의 Span 아래에 있는 그림. 막대가 길수록 오래 걸린 구간임">

| 말 | 뜻 |
|---|---|
| **Trace** | 질문 하나를 처리한 전체 기록 |
| **Span** | Trace 안의 구간 하나. 시작한 때, 걸린 시간, 받은 값, 돌려준 값이 남음 |
| **Langfuse** | 이 기록을 받아 저장하고 화면으로 보여 주는 서비스 |

답을 쓰는 Solar 의 구간 `ChatUpstage` 에는 모델 이름과 토큰 수도 남습니다. 토큰은 모델이 글을 나누어 읽고 쓰는 단위입니다. 질문 유형을 고르는 Jev 의 구간 `TypeSafeClassifier` 에는 받은 값, 돌려준 값, 걸린 시간만 남습니다. `RunnableCallable` 은 다음에 갈 노드를 고르는 함수의 구간입니다.

## 02. 그래프에 연결하기

**콜백**은 그래프가 노드나 모델을 시작하고 끝낼 때마다 호출하는 코드입니다. Langfuse 의 `CallbackHandler` 를 콜백으로 넣으면 그때마다 Span 을 만들어 보냅니다. 그래프의 코드는 고치지 않습니다.

```python
graph.invoke({"messages": [HumanMessage(question)]}, {"callbacks": [CallbackHandler()]})
```

- [ ] `uv run python 01_first_trace.py` 를 실행해 `연결됨` 과 질문 두 개의 답 보기
- [ ] 첫 번째 질문의 `기록:` 뒤에 나온 주소를 브라우저에서 열기
- [ ] 노드 `classify_question`, `find_orders`, `write_answer` 를 차례로 눌러 받은 값(Input), 돌려준 값(Output), 걸린 시간 보기
- [ ] `write_answer` 아래의 `ChatUpstage` 를 눌러, 모델에 보낸 글 전체와 토큰 수 보기

기록은 모아서 보냅니다. 화면에 바로 보이지 않으면 몇 초 뒤에 새로고침합니다. 프로그램이 끝나기 전에는 `langfuse.flush()` 로 남은 기록을 모두 보냅니다.

## 03. 직접 하기: 누가 어느 대화에서 물었는지 남기기

기록이 쌓이면 "1번 고객의 어제 대화" 처럼 골라 보게 됩니다. 이때 쓸 값을 `metadata` 에 정해진 이름으로 넣습니다.

| 이름 | 넣는 값 | Langfuse 화면 |
|---|---|---|
| `langfuse_user_id` | 고객 번호 | **Users** 에서 고객마다 모아 봄 |
| `langfuse_session_id` | 대화 번호 | **Sessions** 에서 대화마다 모아 봄 |

- [ ] TODO 1: `make_config` 에 `metadata` 한 줄 더하기
- [ ] 다시 실행한 뒤, Langfuse 의 왼쪽 메뉴 **Sessions** 에서 `first` 를 열어 질문 두 개가 한 대화에 모였는지 보기

기록에는 고객이 쓴 글과 답이 그대로 남습니다. 이름이나 전화번호 대신 고객 번호를 넣고, 비밀번호와 로그인 토큰은 기록하지 않습니다.
