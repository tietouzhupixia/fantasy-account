from dataclasses import dataclass
from datetime import date
from random import Random


@dataclass(frozen=True, slots=True)
class IncomeItem:
    name: str
    amount_yuan: int


@dataclass(frozen=True, slots=True)
class IncomeClaim:
    claim_date: date
    items: tuple[IncomeItem, ...]

    @property
    def total_yuan(self) -> int:
        return sum(item.amount_yuan for item in self.items)


class AlreadyClaimedError(ValueError):
    """Raised when a virtual income has already been claimed for a date."""


_BONUS_RANGES: tuple[tuple[str, int, int], ...] = (
    ("项目奖金", 6_666, 18_888),
    ("加班补偿", 3_000, 12_000),
    ("情绪稳定奖金", 8_888, 28_888),
    ("准时下班奖励", 6_666, 16_666),
    ("没有开会补贴", 3_666, 13_666),
    ("摸鱼绩效奖", 8_888, 18_888),
    ("被领导表扬补贴", 6_666, 16_666),
    ("精神损失补偿", 9_999, 39_999),
    ("周一生存奖励", 8_888, 28_888),
    ("拒绝无效需求奖金", 18_888, 48_888),
    ("保持微笑奖金", 888, 8_888),
    ("需求一次说清奖励", 9_999, 29_999),
)


def generate_income_claim(claim_date: date, rng: Random) -> IncomeClaim:
    salary = IncomeItem("基本工资", rng.randint(18_888, 38_888))
    bonus_count = rng.randint(2, 4)
    selected_bonuses = rng.sample(_BONUS_RANGES, k=bonus_count)
    bonuses = tuple(
        IncomeItem(name, rng.randint(minimum_yuan, maximum_yuan))
        for name, minimum_yuan, maximum_yuan in selected_bonuses
    )
    return IncomeClaim(claim_date=claim_date, items=(salary, *bonuses))


def claim_daily_income(
    claim_date: date,
    *,
    last_claim_date: date | None,
    rng: Random,
) -> IncomeClaim:
    if last_claim_date == claim_date:
        raise AlreadyClaimedError("今日工资已经领取，明天再来给自己发奖金吧。")
    return generate_income_claim(claim_date, rng)

