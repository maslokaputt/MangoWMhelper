#!/usr/bin/env bash
set -euo pipefail

APP_NAME="MangoWM Helper"
BUILD_DIR="build_stage"
DIST_DIR="dist"

rm -rf "$BUILD_DIR" "$DIST_DIR"
mkdir -p "$BUILD_DIR" "$DIST_DIR"

cp -r main.py parser ui assets "$BUILD_DIR/"
find "$BUILD_DIR" -name "__pycache__" -exec rm -rf {} +

python3 -m zipapp "$BUILD_DIR" \
    -o "$DIST_DIR/$APP_NAME" \
    -p "/usr/bin/env python3" \
    -m "main:main" \
    -c

chmod +x "$DIST_DIR/$APP_NAME"
rm -rf "$BUILD_DIR"

echo "Done -> $DIST_DIR/$APP_NAME"
