from pathlib import Path

from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIRECTORY = PROJECT_ROOT / "assets" / "products"
ATLAS_DIRECTORY = Path(
    r"C:\Users\98533\.codex\generated_images\019f591d-5641-7730-b0b3-3060a8b2ec72"
)

ATLASES = (
    (
        "exec-180f93b2-1dbe-462f-9fab-2a70f01a19bc.png",
        3,
        2,
        ("digital-01", "digital-02", "digital-03", "digital-04", "digital-05", "digital-06"),
    ),
    (
        "exec-3106ecb9-3cf0-4cf7-9dc8-b332910771f2.png",
        3,
        2,
        ("car-01", "car-02", "car-03", "car-04", "car-05", "car-06"),
    ),
    (
        "exec-954e1640-a123-43b6-8d1f-8f6915879419.png",
        3,
        2,
        ("home-01", "home-02", "home-03", "home-04", "home-05", "home-06"),
    ),
    (
        "exec-0c2db9b9-2462-4be9-93bb-bb2c23e29371.png",
        4,
        2,
        (
            "relief-01",
            "relief-02",
            "relief-03",
            "relief-04",
            "relief-05",
            "relief-06",
            "relief-07",
            "relief-08",
        ),
    ),
    (
        "exec-a3bf5410-f27d-4491-91d3-0391128bea50.png",
        3,
        2,
        ("heart-01", "heart-02", "heart-03", "heart-04", "heart-05", "heart-06"),
    ),
    (
        "exec-e6ebd284-6c0c-4d1a-a2ed-2fb6bd6ef250.png",
        3,
        2,
        ("weird-01", "weird-02", "weird-03", "weird-04", "weird-05", "weird-06"),
    ),
)


def slice_atlas(
    source_path: Path, columns: int, rows: int, product_ids: tuple[str, ...]
) -> None:
    image = Image.open(source_path).convert("RGB")
    cell_width = image.width // columns
    cell_height = image.height // rows
    for index, product_id in enumerate(product_ids):
        column = index % columns
        row = index // columns
        box = (
            column * cell_width,
            row * cell_height,
            (column + 1) * cell_width,
            (row + 1) * cell_height,
        )
        output = image.crop(box).resize((512, 512), Image.Resampling.LANCZOS)
        output.save(OUTPUT_DIRECTORY / f"{product_id}.webp", "WEBP", quality=88)


def main() -> None:
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for filename, columns, rows, product_ids in ATLASES:
        slice_atlas(ATLAS_DIRECTORY / filename, columns, rows, product_ids)


if __name__ == "__main__":
    main()

