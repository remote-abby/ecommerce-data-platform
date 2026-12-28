#!/usr/bin/env bash
set -euo pipefail

cat <<'MSG'
This repository is not yet ready for automated deployment.
The CloudFormation files are scaffold placeholders, not deployable infrastructure.
Complete and validate each stack, then add explicit deploy commands with reviewed parameters.
MSG
exit 2
