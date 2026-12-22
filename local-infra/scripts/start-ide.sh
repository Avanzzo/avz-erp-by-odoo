#!/usr/bin/env bash
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# Inicia somente o PostgreSQL; o IntelliJ executa o Odoo no host.
exec "$SCRIPT_DIR/db-ide.sh" start
