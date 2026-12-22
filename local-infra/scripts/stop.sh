#!/usr/bin/env bash
# Para e remove os containers locais, preservando os volumes de dados.
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
source "$SCRIPT_DIR/lib.sh"
require_docker_compose
ensure_env_file
require_ide_runner_stopped
compose down
