"""공용: lifespan 의존성입니다. 앱이 켜질 때 설정, DB 연결 풀, 모델, 체크포인터, 상담 그래프, 택배사와 Langfuse 의 client 를 한 번 만들고 앱이 꺼질 때까지 함께 씁니다.

lifespan 의존성(Depends(..., scope="lifespan"))은 앱이 켜져 있는 동안 결과를 함께 쓰는 의존성입니다. 다른 lifespan 의존성만 받을 수 있어 모두 scope="lifespan" 입니다.
꺼질 때 정리할 것이 없으면 yield 대신 return 으로 돌려줍니다.
상담 그래프를 만들어 앱에 연결하는 곳이라, 공용 가운데 이 파일만 app/agents 를 import 합니다.
요청마다 연결을 빌리는 일과 회원 확인은 app/api/deps.py 에 있습니다.
직접 하기: 기록을 보내기 전에 전화번호 가리기(TODO 5)
"""

import json
import logging
import re
from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any

import httpx
from fastapi import Depends
from fastapi.encoders import jsonable_encoder
from langchain_core.language_models import BaseChatModel
from langchain_typesafe import TypeSafeClassifier
from langchain_upstage import ChatUpstage
from langfuse import Langfuse
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.agents.shop_graph import Graph, build_graph
from app.core.config import Settings
from app.db.connection import Pool, open_pool, prepare_database

logger = logging.getLogger(__name__)


# ---------- 설명: 준비 순서 ----------
# get_settings(설정) → get_pool(DB 연결 풀), get_classifier(분류기), get_llm(답 모델), get_checkpointer(체크포인터) → get_graph(상담 그래프). 앞의 결과를 뒤의 함수가 인자로 받습니다


# ---------- 설정 ----------
def get_settings() -> Settings:
    """앱이 켜질 때 설정을 한 번 읽습니다."""
    logger.info("설정을 읽습니다")
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings, scope="lifespan")]


# ---------- DB 연결 풀 ----------
def get_pool(settings: SettingsDep) -> Iterator[Pool]:
    """앱이 켜질 때 DB 연결 풀을 만들고 테이블을 준비합니다. 앱이 꺼질 때 연결을 모두 닫습니다."""
    logger.info("DB 연결 풀을 만듭니다")
    if settings.database_url is None:
        raise RuntimeError("DATABASE_URL 을 찾지 못했습니다. compose.yaml 의 app 에 적습니다.")
    with open_pool(settings.database_url.get_secret_value()) as pool:
        with pool.connection() as connection:
            prepare_database(connection)
        yield pool


PoolDep = Annotated[Pool, Depends(get_pool, scope="lifespan")]


# ---------- 분류기 ----------
def get_classifier(settings: SettingsDep) -> TypeSafeClassifier:
    """앱이 켜질 때 질문 유형을 고르는 Jev 를 한 번 만듭니다."""
    logger.info("분류기 Jev 를 만듭니다")
    if settings.timely_api_key is None:
        raise RuntimeError(
            "TIMELY_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 TIMELY_API_KEY=키 한 줄을 적습니다."
        )
    return TypeSafeClassifier(
        model="jev", api_key=settings.timely_api_key, base_url="https://api.timelyrouter.ai", timeout=25
    )


ClassifierDep = Annotated[TypeSafeClassifier, Depends(get_classifier, scope="lifespan")]


# ---------- 답 모델 ----------
def get_llm(settings: SettingsDep) -> BaseChatModel:
    """앱이 켜질 때 답 모델을 한 번 만들고 앱이 꺼질 때까지 씁니다."""
    logger.info("답 모델 %s 를 만듭니다", settings.answer_model)
    if settings.upstage_api_key is None:
        raise RuntimeError(
            "UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 UPSTAGE_API_KEY=키 한 줄을 적습니다."
        )
    return ChatUpstage(
        model=settings.answer_model,
        api_key=settings.upstage_api_key,  # .env 에서 읽은 키
        base_url="https://api.upstage.ai/v1",
        temperature=0,  # 답의 무작위성(0 이면 되도록 같은 답)
        timeout=25,  # 응답을 25초까지 기다립니다
        max_retries=1,  # 실패하면 한 번만 더 보냅니다
        stream_usage=True,  # 실시간 답에서도 토큰 수를 받습니다. 없으면 상담 기록에 비용이 나오지 않습니다
    )


LLMDep = Annotated[BaseChatModel, Depends(get_llm, scope="lifespan")]


# ---------- 체크포인터 ----------
async def get_checkpointer(settings: SettingsDep) -> AsyncIterator[AsyncSqliteSaver]:
    """앱이 켜질 때 대화를 저장할 파일을 열고, 꺼질 때 닫습니다."""
    logger.info("대화 기록 파일 %s 를 엽니다", settings.checkpoint_path.name)
    async with AsyncSqliteSaver.from_conn_string(str(settings.checkpoint_path)) as checkpointer:
        yield checkpointer


CheckpointerDep = Annotated[AsyncSqliteSaver, Depends(get_checkpointer, scope="lifespan")]


# ---------- 상담 그래프 ----------
def get_graph(classifier: ClassifierDep, llm: LLMDep, checkpointer: CheckpointerDep) -> Graph:
    """앱이 켜질 때 상담 그래프를 한 번 만듭니다."""
    return build_graph(classifier, llm, checkpointer)


# GraphDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 앱이 켜질 때 만들어 둔 그래프를 넣어 줍니다
GraphDep = Annotated[Graph, Depends(get_graph, scope="lifespan")]


# ---------- 택배사 서버에 요청하는 client ----------
async def get_courier(settings: SettingsDep) -> AsyncIterator[httpx.AsyncClient]:
    """앱이 켜질 때 택배사 서버에 요청할 client 를 만들고, 꺼질 때 연결을 닫습니다."""
    async with httpx.AsyncClient(base_url=settings.courier_url, timeout=10) as courier:  # 응답을 10초까지 기다립니다
        yield courier


CourierDep = Annotated[httpx.AsyncClient, Depends(get_courier, scope="lifespan")]


# ---------- 직접 하기: 기록을 보내기 전에 전화번호 가리기 ----------
# 고객이 쓴 글은 VM 밖의 Langfuse 에 저장됩니다. 보낸 뒤에는 되돌릴 수 없으므로 앱에서 가린 뒤 보냅니다
# 전화번호의 형식: 01 과 숫자 하나, 숫자 서너 개, 숫자 네 개. \d 는 숫자 하나, -? 는 하이픈이 있어도 되고 없어도 된다는 뜻입니다
PHONE = re.compile(r"01\d-?\d{3,4}-?\d{4}")


def mask_phone(*, data: Any, **kwargs: Any) -> Any:
    """전화번호를 가린 값을 돌려줍니다. Langfuse 가 구간마다 입력, 출력, metadata 를 보내기 전에 호출합니다."""
    # jsonable_encoder(값): 메시지 객체처럼 JSON 으로 바로 못 바꾸는 값을 딕셔너리, 목록, 글자로 바꿉니다
    text = json.dumps(jsonable_encoder(data), ensure_ascii=False)  # 딕셔너리와 목록을 글자 하나로 바꿉니다
    # TODO 5: text 에 든 전화번호를 [전화번호] 로 바꿔 다시 text 에 담습니다
    # PHONE.sub(바꿀 글, 글): 형식에 맞는 부분을 모두 찾아 바꾼 글을 돌려줍니다
    return json.loads(text)


# ---------- 상담 기록을 보내는 client ----------
# release 에 배포한 commit 을 남겨, 고치기 전과 뒤의 기록을 나눠 볼 수 있습니다
def get_langfuse(settings: SettingsDep) -> Iterator[Langfuse]:
    """앱이 켜질 때 Langfuse client 를 만듭니다. 꺼질 때 아직 보내지 않은 기록을 모두 보냅니다."""
    keys = settings.langfuse_public_key, settings.langfuse_secret_key
    logger.info("상담 기록을 Langfuse 에 %s", "보냅니다" if all(keys) else "보내지 않습니다. 키가 없습니다")
    langfuse = Langfuse(
        public_key=keys[0].get_secret_value() if keys[0] else "none",
        secret_key=keys[1].get_secret_value() if keys[1] else "none",
        base_url=settings.langfuse_base_url,
        release=settings.git_sha,
        environment="production",  # 서점 실습의 기록과 나눠 봅니다
        tracing_enabled=all(keys),  # 키가 없으면(CI 의 테스트) 기록을 보내지 않습니다
        # TODO 5: mask= 에 위에서 만든 함수의 이름을 적습니다. 괄호는 붙이지 않습니다. 기록을 보낼 때 Langfuse 가 호출합니다
    )
    yield langfuse
    langfuse.shutdown()


LangfuseDep = Annotated[Langfuse, Depends(get_langfuse, scope="lifespan")]
