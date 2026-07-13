from src.models import Profile
from src.services import calculate_collection_completion


def test_new_profile_starts_with_virtual_balance_and_no_real_money_claim() -> None:
    profile = Profile.create_default()

    assert profile.balance_yuan == 128_732
    assert profile.total_asset_yuan == 0
    assert profile.collection_count == 0


def test_collection_completion_is_bounded_percentage() -> None:
    assert calculate_collection_completion(0, 30) == 0
    assert calculate_collection_completion(9, 30) == 30
    assert calculate_collection_completion(35, 30) == 100

