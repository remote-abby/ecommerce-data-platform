from pathlib import Path


def test_fact_grains_are_documented_separately():
    root = Path(__file__).resolve().parents[2]
    model = (root / "docs/03-data-model.md").read_text()
    assert "one row per `order_item_id`" in model
    assert "one row per `payment_id`" in model
