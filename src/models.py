from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Product:
    product_id: str
    name: str
    category: str
    price_yuan: int
    rarity: str
    description: str
    image_path: str
    image_alt: str


@dataclass(frozen=True, slots=True)
class Profile:
    nickname: str
    balance_yuan: int
    total_asset_yuan: int
    collection_count: int
    today_income_yuan: int

    @classmethod
    def create_default(cls) -> "Profile":
        return cls(
            nickname="今天也很努力的你",
            balance_yuan=128_732,
            total_asset_yuan=0,
            collection_count=0,
            today_income_yuan=0,
        )
