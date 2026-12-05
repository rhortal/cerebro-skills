#!/usr/bin/env bash
# Copy a Granola transcript that granola-sync already put in the vault into the archive,
# WITHOUT reading it: cp only, never cat/grep/head on the transcript file.
# Usage: granola-copy-transcript.sh <granola-id> <destination-file>
# Exit codes: 0 copied; 2 no local transcript (caller falls back to the Granola MCP); 1 usage/other error.
set -euo pipefail

ID="${1:?usage: granola-copy-transcript.sh <granola-id> <destination-file>}"
DEST="${2:?usage: granola-copy-transcript.sh <granola-id> <destination-file>}"
VAULT="${CLAUDE_PROJECT_DIR:-~/Documents/Obsidian/Cerebro/cerebro-work}"
GRANOLA_DIR="${VAULT}/Work/Granola"

# Find the NOTE (not the transcript) whose frontmatter carries this granola_id.
NOTE="$(grep -l -- "^granola_id: ${ID}\$" "${GRANOLA_DIR:?}"/*.md 2>/dev/null | grep -v -- '-transcript\.md$' | head -n 1 || true)"
if [[ -z "${NOTE}" ]]; then
  echo "NO_LOCAL_NOTE ${ID}" >&2
  exit 2
fi

SRC="${NOTE%.md}-transcript.md"
if [[ ! -f "${SRC}" ]]; then
  echo "NO_LOCAL_TRANSCRIPT ${ID}" >&2
  exit 2
fi

mkdir -p "$(dirname -- "${DEST:?}")"
cp -p -- "${SRC}" "${DEST}"
echo "COPIED ${ID} -> ${DEST} ($(wc -c < "${DEST}" | tr -d ' ') bytes)"
