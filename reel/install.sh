#!/usr/bin/env bash
# Verlinkt Skills und Prüfer nach ~/.claude. Danach gibt es /reel in jeder Repo.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
command -v python3 >/dev/null || { echo "Python 3 fehlt."; exit 1; }
mkdir -p ~/.claude/skills ~/.claude/agents
verlinke() {
  if [ -e "$2" ] && [ ! -L "$2" ]; then echo "übersprungen, gibt es schon: $2"; return; fi
  ln -sfn "$1" "$2"; echo "verlinkt: $(basename "$2")"
}
for d in "$ROOT"/skills/*/; do verlinke "${d%/}" ~/.claude/skills/"$(basename "$d")"; done
for f in "$ROOT"/agents/*.md; do verlinke "$f" ~/.claude/agents/"$(basename "$f")"; done
if [ -f "${REEL_PIPELINE:-$HOME/claude-videos/pipeline}/kern.py" ]; then
  echo "Fertig. Wechsle in eine Produkt-Repo und starte: claude \"/reel\""
else
  echo "Verlinkt. Die Video-Pipeline fehlt noch: ${REEL_PIPELINE:-$HOME/claude-videos/pipeline}. Recherche und Skripte gehen auch ohne sie."
fi
