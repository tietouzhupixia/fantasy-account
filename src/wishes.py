from dataclasses import dataclass
from enum import StrEnum


class WishStatus(StrEnum):
    VIRTUALLY_OWNED = "已虚拟拥有"
    STILL_WANTED = "还想买"
    DESIRE_FADED = "欲望已消失"
    ADDED_TO_REAL_LIST = "加入现实愿望清单"
    BOUGHT_IN_REAL_LIFE = "已经现实购买"
    NOT_NEEDED = "其实根本不需要"


@dataclass(frozen=True, slots=True)
class WishSubstitute:
    wish_id: int
    real_name: str
    real_price_yuan: int
    reason: str
    virtual_name: str
    status: WishStatus
    created_at: str


def create_virtual_name(real_name: str) -> str:
    return f"银河{real_name.strip()} X1"


def validate_wish_input(real_name: str, real_price_yuan: int, reason: str) -> tuple[str, str]:
    cleaned_name = real_name.strip()
    cleaned_reason = reason.strip()
    if not cleaned_name:
        raise ValueError("愿望名称不能为空。")
    if len(cleaned_name) > 100:
        raise ValueError("愿望名称不能超过 100 个字符。")
    if real_price_yuan <= 0:
        raise ValueError("现实价格必须大于 0。")
    if len(cleaned_reason) > 500:
        raise ValueError("愿望原因不能超过 500 个字符。")
    return cleaned_name, cleaned_reason
