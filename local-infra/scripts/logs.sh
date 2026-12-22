#!/usr/bin/env bash
# Acompanha os registros dos serviços Compose solicitados pelo operador.
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib.sh
source "$SCRIPT_DIR/lib.sh"
require_docker_compose
ensure_env_file
compose logs --follow --tail=100 "$@"
