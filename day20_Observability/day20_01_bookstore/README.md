# 20일차 실습 01 온라인 서점의 상담 기록하기

온라인 서점의 상담을 Langfuse 에 기록해, 질문 하나를 처리하는 동안 어느 구간이 오래 걸렸는지 찾습니다. 이어서 답을 쓰는 모델의 호출을 LLM 게이트웨이로 보내, 앱의 코드를 고치지 않고 모델을 바꿉니다.

## 01. 파일 안내

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `01_first_trace.py` | 질문마다 기록을 하나씩 남기고 Langfuse 화면에서 읽기 | [1단계](docs/1_first_trace.md) | TODO 1 |
| 2 | `02_spans.py` | 노드 안의 구간을 직접 기록하고, 느린 답의 원인 찾기 | [2단계](docs/2_spans.md) | TODO 2 |
| 3 | `03_gateway.py`, `litellm_config.yaml` | 설정 파일에서 모델을 바꾸고, 모델이 실패하면 예비 모델로 답하기 | [3단계](docs/3_gateway.md) | TODO 3 |

- `bookstore_graph.py`: 17일차의 상담 그래프에 택배사 조회를 더했습니다. 세 단계의 코드가 가져다 쓰는 완성된 코드입니다
- `bookstore.db`: 책 12권과 주문 세 건이 든 SQLite DB 입니다. 수업용 샘플 데이터입니다

## 02. 준비

- [ ] 사이트 문서 [Langfuse 가입과 키 발급](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-langfuse) 을 따라 프로젝트를 만들고 키 발급받기
- [ ] VS Code 에서 저장소 폴더 `sesac-step3-practice` 를 열고, 새 터미널에서 게이트웨이 키로 쓸 값 만들기

  ```bash
  uv run python -c "import secrets; print('sk-' + secrets.token_hex(24))"
  ```

  `token_hex(24)` 는 짐작하기 어려운 48자리 값을 만듭니다. LiteLLM 의 키는 `sk-` 로 시작해야 합니다.

- [ ] 저장소 맨 위 `.env` 에 아래 다섯 줄이 모두 있는지 보기. Langfuse 의 세 줄은 키를 발급받을 때 붙여 넣은 것이고, 나머지 두 줄은 직접 적습니다

  | 줄 | 값 |
  |---|---|
  | `LANGFUSE_PUBLIC_KEY=` | Langfuse 의 프로젝트를 구분하는 값 |
  | `LANGFUSE_SECRET_KEY=` | 기록을 보낼 때 쓰는 비밀 키. `sk-lf-` 로 시작 |
  | `LANGFUSE_BASE_URL=` | `https://jp.cloud.langfuse.com` |
  | `LITELLM_MASTER_KEY=` | 방금 만든 값 |
  | `PYTHONUTF8=` | `1`. Windows 에서 LiteLLM 이 설정 파일의 한글을 읽게 함. Mac 에서도 그대로 적음 |

- [ ] 3단계에서 쓸 LLM 게이트웨이 프로그램 LiteLLM 을 미리 내려받기. 약 740MB 라 몇 분 걸립니다. 버전이 나오면 끝난 것입니다

  ```bash
  uvx --python 3.12 --from "litellm[proxy]==1.114.3" litellm --version
  ```

  `uvx` 는 실습 환경과 따로 설치해 실행하는 명령입니다. `pyproject.toml` 은 바뀌지 않습니다.

## 03. 실행

새 터미널에서 이 폴더로 옮깁니다. LiteLLM 을 내려받는 터미널은 끝날 때까지 닫지 않습니다.

```bash
cd 내작업/day20_Observability/day20_01_bookstore
```

| 단계 | 명령 |
|---|---|
| 1 | `uv run python 01_first_trace.py` |
| 2 | `uv run python 02_spans.py` |
| 3 | 게이트웨이를 켠 뒤([3단계](docs/3_gateway.md) 02절), 다른 터미널에서 `uv run python 03_gateway.py` |

단계마다 교재를 먼저 보고, 예시를 실행한 뒤 TODO 를 채워 다시 실행합니다. 세 단계를 마치면 실습 02 로 갑니다.
