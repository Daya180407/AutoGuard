#!/usr/bin/env bash
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/Daya180407/AutoGuard/main"
TOOL=""

usage() {
  echo "Usage: install.sh [--tool=claude|cursor|windsurf|copilot]"
  echo "Copies SKILL.md to the selected agent's skill directory."
  echo "If --tool is omitted, install.sh detects the agent from the environment."
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --tool=*)
      TOOL="${1#--tool=}"
      ;;
    --tool)
      if [ "$#" -lt 2 ]; then
        echo "Error: --tool needs a value." >&2
        exit 1
      fi
      TOOL="$2"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

detect_tool() {
  if [ -n "${CURSOR_TRACE_ID:-}" ] || [ -d ".cursor" ]; then
    echo "cursor"
  elif [ -n "${WINDSURF_SESSION_ID:-}" ] || [ -d ".windsurf" ] || [ -d "$HOME/.windsurf" ]; then
    echo "windsurf"
  elif [ -n "${CLAUDECODE:-}" ] || command -v claude >/dev/null 2>&1 || [ -d "$HOME/.claude" ]; then
    echo "claude"
  elif [ -n "${GITHUB_COPILOT_AGENT:-}" ] || [ -f ".github/copilot-instructions.md" ] || [ -d ".github/skills" ]; then
    echo "copilot"
  else
    echo "claude"
  fi
}

if [ -z "$TOOL" ]; then
  TOOL="$(detect_tool)"
fi

case "$TOOL" in
  claude)
    TARGET="$HOME/.claude/skills/autoguard/SKILL.md"
    ;;
  cursor)
    TARGET=".cursor/skills/autoguard/SKILL.md"
    ;;
  windsurf)
    TARGET="$HOME/.windsurf/skills/autoguard/SKILL.md"
    ;;
  copilot)
    TARGET=".github/skills/autoguard/SKILL.md"
    ;;
  *)
    echo "Error: unsupported tool '$TOOL'. Use claude, cursor, windsurf, or copilot." >&2
    exit 1
    ;;
esac

SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/SKILL.md" ]; then
  mkdir -p "$(dirname "$TARGET")"
  cp "$SCRIPT_DIR/SKILL.md" "$TARGET"
else
  TMP_FILE="$(mktemp)"
  trap 'rm -f "$TMP_FILE"' EXIT
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$REPO_RAW/SKILL.md" -o "$TMP_FILE"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO "$TMP_FILE" "$REPO_RAW/SKILL.md"
  else
    echo "Error: curl or wget is required for a remote install." >&2
    exit 1
  fi
  if [ ! -s "$TMP_FILE" ]; then
    echo "Error: downloaded SKILL.md is empty." >&2
    exit 1
  fi
  mkdir -p "$(dirname "$TARGET")"
  mv "$TMP_FILE" "$TARGET"
fi

echo "Installed AutoGuard for $TOOL: $TARGET"
