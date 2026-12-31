# 3단계 LLM 게이트웨이로 모델 바꾸기

코드 파일: `03_gateway.py`, `litellm_config.yaml`

이 단계를 마치면 앱의 코드를 고치지 않고 모델을 바꾸고, 모델이 실패할 때 예비 모델이 답하게 할 수 있습니다.

## 01. LLM 게이트웨이

<img src="images/gateway.webp" width="720" alt="서점 상담 그래프가 모델 별칭 chat 과 게이트웨이 키로 LiteLLM 에 요청하고, LiteLLM 은 Solar 에 요청하며 Solar 가 실패하면 예비 모델 GPT-6 Luna 에 요청하는 그림. 모델 회사의 API 키는 LiteLLM 에만 있음">

**LLM 게이트웨이**는 앱과 모델 회사 사이에서 모델 호출을 대신 보내는 서버입니다. **LiteLLM** 으로 만듭니다.

| 게이트웨이가 맡는 것 | 어디에서 정하나 |
|---|---|
| 모델 별칭: 앱은 `chat` 으로 요청하고, 실제 모델은 게이트웨이가 고름 | `litellm_config.yaml` 의 `model_list` |
| 모델 회사의 API 키: 게이트웨이만 가짐. 앱은 게이트웨이 키만 가짐 | `.env` |
| 비용: 응답마다 토큰 수와 단가로 계산 | `litellm_config.yaml` 의 `input_cost_per_token`, `output_cost_per_token` |
| 예비 모델: 첫 모델이 실패하면 이 모델에 요청 | `litellm_config.yaml` 의 `fallbacks` |

`.env` 의 `LITELLM_MASTER_KEY` 는 게이트웨이의 관리자 키입니다. 실습에서는 앱도 이 키를 씁니다. 실무에서는 앱마다 키를 따로 발급해 사용량과 한도를 나눠 관리하고, 발급한 키를 저장할 DB 를 게이트웨이에 연결합니다.

## 02. 게이트웨이 켜기

- [ ] 터미널에서 게이트웨이 켜기. `Uvicorn running on http://127.0.0.1:4000` 이 나오면 켜진 것입니다. 이 터미널은 그대로 둡니다

  ```bash
  uvx --env-file ../../../.env --python 3.12 --from "litellm[proxy]==1.114.3" litellm --config litellm_config.yaml --host 127.0.0.1 --port 4000
  ```

  | 부분 | 뜻 |
  |---|---|
  | `uvx --from "litellm[proxy]==1.114.3" litellm` | 이 버전의 LiteLLM 을 실습 환경과 따로 설치해 실행. `[proxy]` 는 게이트웨이 서버에 필요한 패키지도 함께 설치하라는 뜻 |
  | `--python 3.12` | 파이썬 3.12 로 실행 |
  | `--env-file ../../../.env` | 저장소 맨 위 `.env` 의 키를 환경 변수로 전달 |
  | `--config litellm_config.yaml` | 설정 파일 |
  | `--host 127.0.0.1 --port 4000` | 내 컴퓨터에서만 접속할 수 있게, 4000번 포트로 실행 |

- [ ] 다른 터미널에서 이 폴더로 옮겨 `uv run python 03_gateway.py` 를 실행하고, 출력에 나온 실제 모델이 `openai/solar-mini-4-5` 인지 보기

## 03. 설정만 고쳐 모델 바꾸기

- [ ] `litellm_config.yaml` 에서 `chat` 의 `model` 을 `openai/solar-pro-4` 로 바꾸고, 게이트웨이를 `Ctrl+C` 로 끈 뒤 다시 켜기
- [ ] `uv run python 03_gateway.py` 를 다시 실행해 출력에 나온 실제 모델이 바뀌었는지 보기. 앱의 코드는 고치지 않았습니다
- [ ] `openai/solar-mini-4-5` 로 되돌리기. 단가는 모델마다 다르므로, 실제로 모델을 바꿀 때는 단가 두 줄도 함께 고칩니다

## 04. 직접 하기: 예비 모델 정하기

- [ ] 모델이 실패하는 상황 만들기: `chat` 의 `model` 을 없는 이름 `openai/solar-none` 으로 바꾸고 게이트웨이를 다시 켜기
- [ ] `uv run python 03_gateway.py` 를 실행해 오류가 나는지 보기
- [ ] TODO 3: `litellm_config.yaml` 에 `fallbacks` 두 줄을 적고 게이트웨이를 다시 켜기
- [ ] 다시 실행해 실제 모델이 `openai/gpt-6-luna` 이고, 예비 모델로 넘어간 횟수가 `1` 인지 보기
- [ ] `chat` 의 `model` 을 `openai/solar-mini-4-5` 로 되돌리고, 게이트웨이를 `Ctrl+C` 로 끄기

배포한 쇼핑몰은 게이트웨이 없이 그대로 둡니다. 여러 앱이 여러 모델을 함께 쓸 때 게이트웨이를 두면 키, 비용, 예비 모델을 한곳에서 관리할 수 있습니다.

| 보이는 것 | 할 일 |
|---|---|
| `LITELLM_MASTER_KEY 를 찾지 못했습니다` | 저장소 맨 위 `.env` 에 이 이름의 줄이 있는지 보기 |
| `Connection error` | 게이트웨이를 켠 터미널에 `Uvicorn running` 이 나왔는지 보기 |
| 설정을 고쳤는데 실제 모델이 그대로임 | 게이트웨이를 끄고 다시 켜기. 켤 때 한 번만 설정을 읽음 |
