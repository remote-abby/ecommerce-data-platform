#!/usr/bin/env bash
set -euo pipefail

echo "Teardown is intentionally manual until stack dependencies and retained data policies are validated."
echo "Delete stacks in reverse dependency order; inspect S3 versions, Redshift resources, logs and KMS keys."
exit 2
