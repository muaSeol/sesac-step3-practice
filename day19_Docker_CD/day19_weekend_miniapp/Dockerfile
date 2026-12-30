# 미니 앱의 FastAPI 서버(main.py) 이미지를 만드는 순서입니다
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
ENV UV_NO_DEV=1 UV_NO_CACHE=1 PATH="/app/.venv/bin:$PATH"
WORKDIR /app
# 패키지 목록을 먼저 복사해 설치합니다. 코드만 바뀌면 다시 설치하지 않습니다
COPY pyproject.toml uv.lock ./
RUN uv sync --locked
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
