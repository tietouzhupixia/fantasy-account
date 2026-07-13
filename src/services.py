def calculate_collection_completion(owned_count: int, catalog_count: int) -> int:
    if catalog_count <= 0:
        return 0
    return min(100, max(0, owned_count * 100 // catalog_count))


def format_yuan(amount_yuan: int) -> str:
    return f"¥{amount_yuan:,}"

