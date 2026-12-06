"""Only EX5 files in an operator-configured private folder can be downloaded."""
from pathlib import Path

from django.conf import settings
from django.urls import reverse

from .models import EAProgram

RESOURCES = {
    "sma-bb-ea": {
        "title": "SMA + 볼린저밴드 EA", "type": "ea", "filename": "MOCO_EA_SMA_BB.ex5",
        "program": "moconix-sma-bb-ea",
        "description": "SMA 방향과 밴드 터치로 진입합니다. 기본 신규 진입은 서버시간 03:00~22:00이며, 시간 밖에도 기존 청산 조건은 유지됩니다.",
        "summary": "SMA 방향과 밴드 터치를 이용한 자동매매 EA입니다.",
        "details": [
            {"label": "매수", "text": "SMA 상승 + 밴드 하단 터치"},
            {"label": "매도", "text": "SMA 하락 + 밴드 상단 터치"},
            {"label": "신호 확인", "text": "마감한 봉을 기준으로 확인"},
            {"label": "진입 시간", "text": "서버시간 03:00 이상~22:00 미만 (시작·종료 변경 가능)"},
            {"label": "시간 외", "text": "신규 진입만 제한, 기존 청산 유지·강제 청산 없음"},
            {"label": "청산", "text": "SL·TP 유지 + 반대 밴드 실시간 청산 추가 선택"},
        ],
    },
    "sma-bb-indicator": {
        "title": "SMA + 볼린저밴드 화살표 인디케이터", "type": "indicator", "filename": "MOCO_indi_SMA_BB_Arrow.ex5",
        "program": "moconix-sma-bb-arrow",
        "description": "SMA와 볼린저밴드 상·하단을 표시하고, 조건이 확정된 봉에 매수·매도 화살표를 표시합니다.",
        "summary": "SMA·볼린저밴드와 매수·매도 화살표를 표시합니다.",
        "details": [
            {"label": "이동평균", "text": "설정한 기간의 SMA 표시"},
            {"label": "볼린저밴드", "text": "상단·하단 밴드 표시"},
            {"label": "매수 신호", "text": "조건을 만족한 봉 저가 아래에 화살표"},
            {"label": "매도 신호", "text": "조건을 만족한 봉 고가 위에 화살표"},
        ],
    },
    "auth-bridge": {
        "title": "인디케이터 인증 EA", "type": "helper", "filename": "MOCONIX_AuthBridge.ex5",
        "description": "인디케이터 실행을 위한 계좌 인증용 EA입니다. 주문 기능은 없습니다.",
    },
}


def resource_path(resource_id):
    metadata = RESOURCES.get(resource_id)
    configured = getattr(settings, "MOCONIX_UTILITY_DOWNLOAD_DIR", "")
    if not metadata or not configured:
        return None
    if metadata.get("program") and not EAProgram.objects.filter(
        code=metadata["program"], program_type=metadata["type"], is_active=True,
    ).exists():
        return None
    root = Path(configured).resolve()
    path = root / metadata["filename"]
    if path.is_symlink() or not path.is_file() or path.resolve().parent != root:
        return None
    return path


def available_resources():
    return [{"id": key, **{field: value for field, value in metadata.items() if field != "program"}, "download_url": reverse("utility-download", args=[key])}
            for key, metadata in RESOURCES.items() if resource_path(key) is not None]
