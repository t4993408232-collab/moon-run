#!/bin/bash
set -e

pip install pygbag pygame-ce

# pygbag builds into build/web/
python -m pygbag --build --ume_block 0 --template noctx.tmpl main.py

echo "Build complete. Output: build/web/"
