import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from src.income import AlreadyClaimedError, IncomeClaim, IncomeItem
from src.models import Profile
from src.gamification import (
    ACHIEVEMENTS,
    AchievementDefinition,
    AchievementUnlock,
    DailyTaskCompletion,
    daily_task_by_id,
)
from src.wishes import WishStatus, WishSubstitute, create_virtual_name, validate_wish_input


@dataclass(frozen=True, slots=True)
class PurchaseLine:
    product_id: str
    product_name: str
    unit_price_yuan: int
    quantity: int

    @property
    def total_yuan(self) -> int:
        return self.unit_price_yuan * self.quantity


@dataclass(frozen=True, slots=True)
class CheckoutReceipt:
    checkout_id: str
    total_yuan: int


class InsufficientBalanceError(ValueError):
    """Raised when a virtual purchase costs more than the available balance."""


class SQLiteRepository:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection, connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS profile (
                    profile_id INTEGER PRIMARY KEY CHECK (profile_id = 1),
                    nickname TEXT NOT NULL,
                    balance_yuan INTEGER NOT NULL CHECK (balance_yuan >= 0)
                );

                CREATE TABLE IF NOT EXISTS income_claims (
                    claim_date TEXT PRIMARY KEY,
                    total_yuan INTEGER NOT NULL CHECK (total_yuan > 0)
                );

                CREATE TABLE IF NOT EXISTS income_items (
                    claim_date TEXT NOT NULL,
                    line_index INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    amount_yuan INTEGER NOT NULL CHECK (amount_yuan > 0),
                    PRIMARY KEY (claim_date, line_index),
                    FOREIGN KEY (claim_date) REFERENCES income_claims(claim_date)
                );

                CREATE TABLE IF NOT EXISTS checkouts (
                    checkout_id TEXT PRIMARY KEY,
                    total_yuan INTEGER NOT NULL CHECK (total_yuan > 0)
                );

                CREATE TABLE IF NOT EXISTS purchases (
                    purchase_id INTEGER PRIMARY KEY,
                    checkout_id TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    unit_price_yuan INTEGER NOT NULL CHECK (unit_price_yuan > 0),
                    quantity INTEGER NOT NULL CHECK (quantity > 0),
                    FOREIGN KEY (checkout_id) REFERENCES checkouts(checkout_id),
                    UNIQUE (checkout_id, product_id)
                );

                CREATE TABLE IF NOT EXISTS wishlist_substitutes (
                    wish_id INTEGER PRIMARY KEY,
                    real_name TEXT NOT NULL,
                    real_price_yuan INTEGER NOT NULL CHECK (real_price_yuan > 0),
                    reason TEXT NOT NULL,
                    virtual_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS achievement_unlocks (
                    achievement_id TEXT PRIMARY KEY,
                    reward_yuan INTEGER NOT NULL CHECK (reward_yuan > 0)
                );

                CREATE TABLE IF NOT EXISTS daily_task_rewards (
                    task_date TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    reward_yuan INTEGER NOT NULL CHECK (reward_yuan > 0),
                    PRIMARY KEY (task_date, task_id)
                );
                """
            )
            connection.execute(
                """
                INSERT OR IGNORE INTO profile (profile_id, nickname, balance_yuan)
                VALUES (1, ?, ?)
                """,
                ("今天也很努力的你", 128_732),
            )

    def get_profile(self, today: date) -> Profile:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT p.nickname, p.balance_yuan,
                       COALESCE((
                           SELECT total_yuan FROM income_claims WHERE claim_date = ?
                       ), 0) AS today_income_yuan,
                       COALESCE((
                           SELECT SUM(unit_price_yuan * quantity) FROM purchases
                       ), 0) AS total_asset_yuan,
                       COALESCE((SELECT SUM(quantity) FROM purchases), 0) AS collection_count
                FROM profile AS p
                WHERE p.profile_id = 1
                """,
                (today.isoformat(),),
            ).fetchone()
        if row is None:
            raise RuntimeError("虚拟账户初始化失败。")
        return Profile(
            nickname=row["nickname"],
            balance_yuan=row["balance_yuan"],
            total_asset_yuan=row["total_asset_yuan"],
            collection_count=row["collection_count"],
            today_income_yuan=row["today_income_yuan"],
        )

    def add_virtual_balance(self, amount_yuan: int) -> None:
        if amount_yuan <= 0:
            raise ValueError("虚拟补贴金额必须为正整数。")
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "UPDATE profile SET balance_yuan = balance_yuan + ? WHERE profile_id = 1",
                (amount_yuan,),
            )

    def get_income_claim(self, claim_date: date) -> IncomeClaim | None:
        with closing(self._connect()) as connection:
            claim_row = connection.execute(
                "SELECT claim_date FROM income_claims WHERE claim_date = ?",
                (claim_date.isoformat(),),
            ).fetchone()
            if claim_row is None:
                return None
            item_rows = connection.execute(
                """
                SELECT name, amount_yuan
                FROM income_items
                WHERE claim_date = ?
                ORDER BY line_index
                """,
                (claim_date.isoformat(),),
            ).fetchall()
        return IncomeClaim(
            claim_date=date.fromisoformat(claim_row["claim_date"]),
            items=tuple(
                IncomeItem(row["name"], row["amount_yuan"]) for row in item_rows
            ),
        )

    def record_income_claim(self, claim: IncomeClaim) -> None:
        try:
            with closing(self._connect()) as connection, connection:
                connection.execute(
                    "INSERT INTO income_claims (claim_date, total_yuan) VALUES (?, ?)",
                    (claim.claim_date.isoformat(), claim.total_yuan),
                )
                connection.executemany(
                    """
                    INSERT INTO income_items
                        (claim_date, line_index, name, amount_yuan)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        (
                            claim.claim_date.isoformat(),
                            index,
                            item.name,
                            item.amount_yuan,
                        )
                        for index, item in enumerate(claim.items)
                    ),
                )
                connection.execute(
                    """
                    UPDATE profile
                    SET balance_yuan = balance_yuan + ?
                    WHERE profile_id = 1
                    """,
                    (claim.total_yuan,),
                )
        except sqlite3.IntegrityError as error:
            raise AlreadyClaimedError(
                "今日工资已经领取，明天再来给自己发奖金吧。"
            ) from error

    def checkout(
        self, checkout_id: str, lines: tuple[PurchaseLine, ...]
    ) -> CheckoutReceipt:
        if not lines:
            raise ValueError("购物车为空，不能结算。")
        if len({line.product_id for line in lines}) != len(lines):
            raise ValueError("购物车中存在重复商品，请先合并数量。")
        if any(line.unit_price_yuan <= 0 or line.quantity <= 0 for line in lines):
            raise ValueError("购买金额和数量必须为正整数。")

        total_yuan = sum(line.total_yuan for line in lines)
        try:
            with closing(self._connect()) as connection, connection:
                existing = connection.execute(
                    "SELECT total_yuan FROM checkouts WHERE checkout_id = ?",
                    (checkout_id,),
                ).fetchone()
                if existing is not None:
                    return CheckoutReceipt(checkout_id, existing["total_yuan"])

                balance_row = connection.execute(
                    "SELECT balance_yuan FROM profile WHERE profile_id = 1"
                ).fetchone()
                if balance_row is None:
                    raise RuntimeError("虚拟账户初始化失败。")
                if balance_row["balance_yuan"] < total_yuan:
                    raise InsufficientBalanceError("虚拟余额不足，先去领取工资吧。")

                connection.execute(
                    "INSERT INTO checkouts (checkout_id, total_yuan) VALUES (?, ?)",
                    (checkout_id, total_yuan),
                )
                connection.executemany(
                    """
                    INSERT INTO purchases
                        (checkout_id, product_id, product_name, unit_price_yuan, quantity)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        (
                            checkout_id,
                            line.product_id,
                            line.product_name,
                            line.unit_price_yuan,
                            line.quantity,
                        )
                        for line in lines
                    ),
                )
                connection.execute(
                    "UPDATE profile SET balance_yuan = balance_yuan - ? WHERE profile_id = 1",
                    (total_yuan,),
                )
        except sqlite3.IntegrityError:
            existing_receipt = self._get_checkout_receipt(checkout_id)
            if existing_receipt is not None:
                return existing_receipt
            raise
        return CheckoutReceipt(checkout_id, total_yuan)

    def _get_checkout_receipt(self, checkout_id: str) -> CheckoutReceipt | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT total_yuan FROM checkouts WHERE checkout_id = ?", (checkout_id,)
            ).fetchone()
        if row is None:
            return None
        return CheckoutReceipt(checkout_id, row["total_yuan"])

    def list_purchases(self) -> tuple[PurchaseLine, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT product_id, product_name, unit_price_yuan, quantity
                FROM purchases
                ORDER BY purchase_id
                """
            ).fetchall()
        return tuple(
            PurchaseLine(
                row["product_id"],
                row["product_name"],
                row["unit_price_yuan"],
                row["quantity"],
            )
            for row in rows
        )

    def add_wish_substitute(
        self, real_name: str, real_price_yuan: int, reason: str
    ) -> WishSubstitute:
        cleaned_name, cleaned_reason = validate_wish_input(
            real_name, real_price_yuan, reason
        )
        virtual_name = create_virtual_name(cleaned_name)
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                """
                INSERT INTO wishlist_substitutes
                    (real_name, real_price_yuan, reason, virtual_name, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    cleaned_name,
                    real_price_yuan,
                    cleaned_reason,
                    virtual_name,
                    WishStatus.VIRTUALLY_OWNED.value,
                ),
            )
            row = connection.execute(
                "SELECT * FROM wishlist_substitutes WHERE wish_id = ?",
                (cursor.lastrowid,),
            ).fetchone()
        if row is None:
            raise RuntimeError("愿望替身保存失败。")
        return self._row_to_wish(row)

    def list_wish_substitutes(self) -> tuple[WishSubstitute, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT * FROM wishlist_substitutes ORDER BY wish_id DESC"
            ).fetchall()
        return tuple(self._row_to_wish(row) for row in rows)

    def update_wish_status(
        self, wish_id: int, status: WishStatus
    ) -> WishSubstitute:
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "UPDATE wishlist_substitutes SET status = ? WHERE wish_id = ?",
                (status.value, wish_id),
            )
            row = connection.execute(
                "SELECT * FROM wishlist_substitutes WHERE wish_id = ?", (wish_id,)
            ).fetchone()
        if row is None:
            raise ValueError("找不到这个愿望替身。")
        return self._row_to_wish(row)

    def evaluate_achievements(self) -> tuple[AchievementUnlock, ...]:
        unlocked: list[AchievementUnlock] = []
        for definition in ACHIEVEMENTS:
            if self._achievement_condition_met(definition):
                if self._unlock_achievement(definition):
                    unlocked.append(
                        AchievementUnlock(
                            definition.achievement_id,
                            definition.title,
                            definition.reward_yuan,
                        )
                    )
        return tuple(unlocked)

    def _achievement_condition_met(self, definition: AchievementDefinition) -> bool:
        queries = {
            "first_income": "SELECT EXISTS(SELECT 1 FROM income_claims)",
            "first_purchase": "SELECT EXISTS(SELECT 1 FROM purchases)",
            "mental_service": "SELECT EXISTS(SELECT 1 FROM purchases WHERE product_id LIKE 'relief-%')",
        }
        with closing(self._connect()) as connection:
            row = connection.execute(queries[definition.achievement_id]).fetchone()
        return bool(row[0])

    def _unlock_achievement(self, definition: AchievementDefinition) -> bool:
        try:
            with closing(self._connect()) as connection, connection:
                connection.execute(
                    "INSERT INTO achievement_unlocks (achievement_id, reward_yuan) VALUES (?, ?)",
                    (definition.achievement_id, definition.reward_yuan),
                )
                connection.execute(
                    "UPDATE profile SET balance_yuan = balance_yuan + ? WHERE profile_id = 1",
                    (definition.reward_yuan,),
                )
        except sqlite3.IntegrityError:
            return False
        return True

    def complete_daily_task(
        self, task_date: date, task_id: str
    ) -> DailyTaskCompletion | None:
        task = daily_task_by_id(task_id)
        try:
            with closing(self._connect()) as connection, connection:
                connection.execute(
                    """
                    INSERT INTO daily_task_rewards (task_date, task_id, reward_yuan)
                    VALUES (?, ?, ?)
                    """,
                    (task_date.isoformat(), task.task_id, task.reward_yuan),
                )
                connection.execute(
                    "UPDATE profile SET balance_yuan = balance_yuan + ? WHERE profile_id = 1",
                    (task.reward_yuan,),
                )
        except sqlite3.IntegrityError:
            return None
        return DailyTaskCompletion(task.task_id, task.title, task.reward_yuan)

    def list_unlocked_achievement_ids(self) -> tuple[str, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT achievement_id FROM achievement_unlocks ORDER BY achievement_id"
            ).fetchall()
        return tuple(row["achievement_id"] for row in rows)

    def list_completed_daily_task_ids(self, task_date: date) -> tuple[str, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT task_id FROM daily_task_rewards WHERE task_date = ? ORDER BY task_id",
                (task_date.isoformat(),),
            ).fetchall()
        return tuple(row["task_id"] for row in rows)

    @staticmethod
    def _row_to_wish(row: sqlite3.Row) -> WishSubstitute:
        return WishSubstitute(
            wish_id=row["wish_id"],
            real_name=row["real_name"],
            real_price_yuan=row["real_price_yuan"],
            reason=row["reason"],
            virtual_name=row["virtual_name"],
            status=WishStatus(row["status"]),
            created_at=row["created_at"],
        )
