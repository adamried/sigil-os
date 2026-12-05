#!/bin/bash
# render-diagrams.sh: render docs/diagrams/src/*.mmd to docs/diagrams/*.svg.
#
# The diagrams in the README and docs are SVG files, so they look the same
# everywhere Markdown is shown. Their source is Mermaid text. To change a
# diagram, edit its .mmd file and run this script, then commit both files.
#
# Usage:
#   scripts/render-diagrams.sh            render every diagram
#   scripts/render-diagrams.sh <name>     render one, for example build-loop
#
# Needs Node.js. The Mermaid CLI is fetched by npx at the pinned version and
# brings its own browser. To use a browser that is already installed, point
# MERMAID_PUPPETEER_CONFIG at a Puppeteer config file.

set -e

MERMAID_CLI_VERSION="11.17.1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/docs/diagrams/src"
OUT="$ROOT/docs/diagrams"

EXTRA=()
if [ -n "$MERMAID_PUPPETEER_CONFIG" ]; then
    EXTRA=(-p "$MERMAID_PUPPETEER_CONFIG")
fi

count=0
for src in "$SRC"/${1:-*}.mmd; do
    [ -f "$src" ] || { echo "No diagram source matches: $src" >&2; exit 2; }
    name="$(basename "$src" .mmd)"
    npx -y "@mermaid-js/mermaid-cli@$MERMAID_CLI_VERSION" \
        -i "$src" -o "$OUT/$name.svg" \
        -c "$SRC/mermaid.config.json" -b white -q "${EXTRA[@]}"
    echo "rendered docs/diagrams/$name.svg"
    count=$((count + 1))
done
echo "$count diagram(s) rendered"
