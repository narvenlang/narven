#!/bin/bash
# run_nvc.sh - runs nvc.py with optional flags

if [ $# -eq 0 ]; then
    # No arguments, run nvc.py alone
    python3 nvc.py
else
    # Run nvc.py with all passed flags
    python3 nvc.py "$@"
fi