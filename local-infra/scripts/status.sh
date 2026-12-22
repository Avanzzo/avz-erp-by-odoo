#!/usr/bin/env bash
# Exibe a situação atual dos serviços definidos no Compose local.
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
source "$SCRIPT_DIR/lib.sh"
require_docker_compose
ensure_env_file
compose ps
