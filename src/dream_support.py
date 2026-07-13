from dataclasses import dataclass
from enum import StrEnum
from random import Random, SystemRandom


class DreamSupportKind(StrEnum):
    SUBSIDY = "subsidy"
    RANDOM_BONUS = "random_bonus"
    FUTURE_LOAN = "future_loan"
    BILLIONAIRE_MODE = "billionaire_mode"


@dataclass(frozen=True, slots=True)
class DreamSupport:
    kind: DreamSupportKind
    title: str
    grant_yuan: int
    message: str


def calculate_dream_support(
    kind: DreamSupportKind,
    balance_yuan: int,
    cart_total_yuan: int,
    rng: Random | None = None,
) -> DreamSupport:
    if balance_yuan < 0 or cart_total_yuan <= balance_yuan:
        raise ValueError("仅在虚拟余额不足时提供梦想支持。")

    shortfall_yuan = cart_total_yuan - balance_yuan
    if kind is DreamSupportKind.SUBSIDY:
        return DreamSupport(kind, "梦想补贴到账", shortfall_yuan, "梦想不该因为差一点而暂停。")
    if kind is DreamSupportKind.FUTURE_LOAN:
        return DreamSupport(kind, "未来的你已签收", shortfall_yuan, "未来的你说：今天先开心，账单不存在。")
    if kind is DreamSupportKind.BILLIONAIRE_MODE:
        grant_yuan = max(shortfall_yuan, 1_000_000_000 - balance_yuan)
        return DreamSupport(
            kind,
            "世界首富模式已开启",
            grant_yuan,
            "从现在起，价格只是你收藏故事里的一个逗号。",
        )
    if kind is DreamSupportKind.RANDOM_BONUS:
        source = rng or SystemRandom()
        grant_yuan = source.randint(8_888, max(8_888, shortfall_yuan))
        return DreamSupport(
            kind,
            "随机奖金到账",
            grant_yuan,
            "宇宙刚好看见了你想快乐一下。",
        )
    raise ValueError("未知的梦想支持类型。")
