# 2단계 느린 구간 찾기

코드 파일: `02_spans.py`

이 단계를 마치면 노드 안에서 외부 서버에 요청한 구간을 따로 기록하고, 답이 느릴 때 어느 구간 때문인지 찾을 수 있습니다.

## 01. 직접 만드는 Span

콜백은 노드와 모델 호출을 기록합니다. 배송 조회 노드가 느리면, DB 때문인지 택배사 때문인지는 알 수 없습니다. 알고 싶은 구간을 `with` 로 감싸면 그 구간이 Span 으로 남습니다.

```python
with langfuse.start_as_current_observation(name="책 세기", as_type="span", input=category) as span:
    rows = read_rows("SELECT title FROM books WHERE category = ?", (category,))
    span.update(output=len(rows), metadata={"category": category})
```

- `name`, `input`: Span 의 이름과 받은 값
- `as_type="span"`: 모델 호출이 아닌 일반 구간
- `span.update(output=..., metadata=...)`: 돌려준 값과, 나중에 찾을 때 쓸 값

노드 안에서 만든 Span 은 그 노드의 기록 아래에 들어갑니다. 실습 02 의 쇼핑몰처럼 노드가 `async def` 이면, 콜백에 `run_inline = True` 도 정해야 합니다.

## 02. 직접 하기: 택배사에 묻는 구간

- [ ] `uv run python 02_spans.py` 를 실행해 `평소` 와 `택배사가 느릴 때` 의 걸린 시간 비교하기
- [ ] 느릴 때의 기록을 열어 보기. `find_orders` 가 오래 걸린 것까지만 알 수 있습니다
- [ ] TODO 2: `ask_courier_with_span` 에서 택배사에 묻는 두 줄을 Span 으로 남기기
- [ ] 다시 실행해 `평소` 와 `택배사가 느릴 때` 의 새 기록을 열고, `find_orders` 아래에 `택배사 조회` 가 생겼는지 보기
- [ ] 두 기록에서 구간마다 걸린 시간을 비교해, `택배사 조회` 에서 시간이 늘었는지 보기

## 03. OpenTelemetry

**OpenTelemetry** 는 Trace 와 Span 을 남기고 보내는 방법을 정한 공통 표준입니다. Langfuse 의 파이썬 패키지도 이 표준으로 기록을 만듭니다. 그래서 같은 기록을 이 표준을 받는 다른 도구에도 보낼 수 있습니다.
