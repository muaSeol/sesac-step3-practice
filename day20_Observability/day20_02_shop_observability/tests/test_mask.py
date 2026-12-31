"""기록을 보내기 전에 전화번호를 가리는지 확인합니다. DB 를 쓰지 않아 내 컴퓨터에서도 실행합니다.

실행: uv run pytest tests/test_mask.py
"""

from app.core.deps import mask_phone


def test_mask_phone() -> None:
    """전화번호만 바뀌고 나머지 글은 그대로입니다."""
    masked = mask_phone(data={"question": "주문한 의자 언제 와요? 제 번호는 010-1234-5678 이에요"})
    assert masked == {"question": "주문한 의자 언제 와요? 제 번호는 [전화번호] 이에요"}
