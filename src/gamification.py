from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AchievementDefinition:
    achievement_id: str
    title: str
    reward_yuan: int


@dataclass(frozen=True, slots=True)
class AchievementUnlock:
    achievement_id: str
    title: str
    reward_yuan: int


@dataclass(frozen=True, slots=True)
class DailyTaskDefinition:
    task_id: str
    title: str
    reward_yuan: int


@dataclass(frozen=True, slots=True)
class DailyTaskCompletion:
    task_id: str
    title: str
    reward_yuan: int


ACHIEVEMENTS = (
    AchievementDefinition("first_income", "第一次领取工资", 1_888),
    AchievementDefinition("first_purchase", "第一次购买商品", 2_888),
    AchievementDefinition("mental_service", "给自己买一项精神服务", 6_666),
)

DAILY_TASKS = (
    DailyTaskDefinition("claim_income", "领取今日工资", 1_888),
    DailyTaskDefinition("view_collection", "查看一次收藏室", 888),
    DailyTaskDefinition("buy_mental_service", "购买一项精神服务", 2_888),
)


def daily_task_by_id(task_id: str) -> DailyTaskDefinition:
    for task in DAILY_TASKS:
        if task.task_id == task_id:
            return task
    raise ValueError("未知的每日任务。")
