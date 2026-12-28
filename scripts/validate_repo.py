#!/usr/bin/env python3
"""Lightweight repository scaffold validation."""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["README.md", "docs/02-architecture.md", "docs/03-data-model.md",
            "infrastructure/cloudformation/01-kms.yaml", "src/glue/raw_to_silver.py",
            "sql/04_fact_tables.sql", "scripts/generate_data.py"]


def main() -> None:
    missing = [p for p in REQUIRED if not (ROOT / p).is_file()]
    if missing:
        raise SystemExit(f"Missing required scaffold files: {missing}")
    example = json.loads((ROOT / "infrastructure/parameters/dev.example.json").read_text())
    assert example["ProjectName"] == "ecommerce-platform"
    print(f"Repository scaffold OK: {len(REQUIRED)} required files found")


if __name__ == "__main__":
    main()
