#!/usr/bin/env bash
# Wrapper script to call the aix-transfer-from-board skill

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/transfer_from_board.py"

# Check if Python script exists
if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "Error: transfer_from_board.py not found"
    exit 1
fi

# Run the Python script with arguments
python3.11 "$PYTHON_SCRIPT" "$@"
