#!/usr/bin/env bash

# Flexible launcher for multiple HLL Admin Responder instances
# Usage: ./run-multi.sh --env-prefix EU1_ --env-prefix EU2_ [--tmux | --screen]

set -e

PYTHON_EXEC="venv/bin/python"
ENTRY="run.py"
SESSION_PREFIX="hll-admin-responder"

TMUX=false
SCREEN=false
PREFIXES=()

print_help() {
cat <<EOF
Usage:
  ./run-multi.sh --env-prefix EU1_ --env-prefix EU2_ [--tmux | --screen]

Options:
  --env-prefix <PREFIX>   Specify environment prefix for one server instance (repeatable)
  --tmux                  Run each instance in a tmux session (default: off)
  --screen                Run each instance in a screen session (default: off)
  -h, --help              Show this help and exit

Examples:
  ./run-multi.sh --env-prefix EU1_ --env-prefix EU2_ --tmux
  ./run-multi.sh --env-prefix NA1_ --env-prefix NA2_ --screen
  ./run-multi.sh --env-prefix TEST_
EOF
}

# Parse args
while [[ $# -gt 0 ]]; do
    case "$1" in
        --env-prefix)
            if [[ -z "$2" || "$2" == --* ]]; then
                echo "Missing value after --env-prefix"
                print_help
                exit 1
            fi
            PREFIXES+=("$2")
            shift 2
            ;;
        --tmux)
            TMUX=true
            shift
            ;;
        --screen)
            SCREEN=true
            shift
            ;;
        -h|--help)
            print_help
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            print_help
            exit 1
            ;;
    esac
done

# Validate
if [[ "${#PREFIXES[@]}" -eq 0 ]]; then
    echo "No --env-prefix provided."
    print_help
    exit 1
fi

if [[ "$TMUX" == "true" && "$SCREEN" == "true" ]]; then
    echo "Cannot use both --tmux and --screen. Pick one you silly goose."
    print_help
    exit 1
fi

# Tool checks
if $TMUX && ! command -v tmux >/dev/null 2>&1; then
    echo "tmux is not installed. Please install it or use --screen."
    exit 1
fi

if $SCREEN && ! command -v screen >/dev/null 2>&1; then
    echo "screen is not installed. Please install it or use --tmux."
    exit 1
fi

if [[ ! -x "$PYTHON_EXEC" ]]; then
    echo "Cannot find $PYTHON_EXEC. Did you create and activate the virtual environment?"
    exit 1
fi

# Launch each server
for prefix in "${PREFIXES[@]}"; do
    session="${SESSION_PREFIX}-${prefix%_}"
    cmd="${PYTHON_EXEC} ${ENTRY} --env-prefix ${prefix}"

    if $TMUX; then
        echo "Launching in tmux: $session"
        tmux new-session -d -s "$session" "$cmd"
    elif $SCREEN; then
        echo "Launching in screen: $session"
        screen -dmS "$session" bash -c "$cmd"
    else
        echo "Launching in background: $cmd"
        bash -c "$cmd &"
    fi
done

# After launching, provide help instructions
if $TMUX; then
    echo
    echo "To view a session:   tmux attach -t hll-admin-responder-<PREFIX>"
    echo "To detach:           Ctrl + B, then D"
    echo "To list sessions:    tmux list-sessions"
    echo
elif $SCREEN; then
    echo
    echo "To view a session:   screen -r hll-admin-responder-<PREFIX>"
    echo "To detach:           Ctrl + A, then D"
    echo "To list sessions:    screen -ls"
    echo
fi