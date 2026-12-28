"""AWS Glue job entry point: raw -> silver.

Implementation TODOs:
- Parse Glue job arguments (including batch_id and source prefixes).
- Read explicit schemas for all five entities.
- Validate keys/types and CDC metadata.
- Deduplicate deterministically by business key + source_sequence.
- Write accepted Parquet rows to Silver and rejects to Quarantine.
- Emit structured aggregate metrics; never log source PII.
"""


def main() -> None:
    raise NotImplementedError("raw_to_silver is a design scaffold; implementation is pending")


if __name__ == "__main__":
    main()
