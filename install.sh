#!/usr/bin/env bash
# One-line installer for agent-audit-skills (macOS / Linux / WSL / Git Bash).
#
#   curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash
#
# Options (pass after `bash -s --`):
#   --agent <name>   claude | codex | cursor | gemini | copilot | opencode | goose | agents | all
#                    (repeatable; default: every agent whose home folder exists, plus ~/.agents/skills)
#   --project        install into the current project (./.claude/skills etc.) instead of your home folder
#   --skill <name>   install only this skill (repeatable; default: all skills)
#   --ref <branch>   git branch or tag to install from (default: main)
#   --uninstall      remove the skills installed by this script
#
# Examples:
#   curl -fsSL .../install.sh | bash -s -- --agent claude --agent cursor
#   curl -fsSL .../install.sh | bash -s -- --project --skill database-audit
#
# The script only copies folders from the GitHub repository into your agent's skills directory.
# It needs git (or curl + tar). It does not run any skill code.

set -euo pipefail

REPO="asadchaudhary79/agent-audit-skills"
REF="main"
SCOPE="global"
AGENTS=()
SKILLS=()
UNINSTALL=0

while [ $# -gt 0 ]; do
  case "$1" in
    --agent) AGENTS+=("$2"); shift 2 ;;
    --project) SCOPE="project"; shift ;;
    --skill) SKILLS+=("$2"); shift 2 ;;
    --ref) REF="$2"; shift 2 ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help) sed -n '2,22p' "$0" 2>/dev/null || true; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

# agent -> "global_dir|project_dir"
dir_for() {
  case "$1" in
    claude)   echo "$HOME/.claude/skills|.claude/skills" ;;
    codex)    echo "${CODEX_HOME:-$HOME/.codex}/skills|.agents/skills" ;;
    cursor)   echo "$HOME/.cursor/skills|.cursor/skills" ;;
    gemini)   echo "$HOME/.gemini/skills|.gemini/skills" ;;
    copilot)  echo "$HOME/.copilot/skills|.github/skills" ;;
    opencode) echo "$HOME/.config/opencode/skills|.opencode/skills" ;;
    goose)    echo "$HOME/.config/goose/skills|.goose/skills" ;;
    agents)   echo "$HOME/.agents/skills|.agents/skills" ;;
    *) return 1 ;;
  esac
}
ALL_AGENTS=(claude codex cursor gemini copilot opencode goose agents)

if [ ${#AGENTS[@]} -eq 0 ]; then
  [ -d "$HOME/.claude" ] && AGENTS+=(claude)
  [ -d "${CODEX_HOME:-$HOME/.codex}" ] && AGENTS+=(codex)
  [ -d "$HOME/.cursor" ] && AGENTS+=(cursor)
  [ -d "$HOME/.gemini" ] && AGENTS+=(gemini)
  [ -d "$HOME/.copilot" ] && AGENTS+=(copilot)
  [ -d "$HOME/.config/opencode" ] && AGENTS+=(opencode)
  [ -d "$HOME/.config/goose" ] && AGENTS+=(goose)
  AGENTS+=(agents)
elif [ "${AGENTS[0]}" = "all" ]; then
  AGENTS=("${ALL_AGENTS[@]}")
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ $UNINSTALL -eq 0 ] && [ -n "${AAS_SOURCE:-}" ]; then
  # Local install from a checkout (for contributors): AAS_SOURCE=/path/to/agent-audit-skills bash install.sh
  mkdir -p "$TMP/repo" && cp -R "$AAS_SOURCE/skills" "$TMP/repo/skills"
  SRC="$TMP/repo/skills"
  if [ ${#SKILLS[@]} -eq 0 ]; then for d in "$SRC"/*/; do SKILLS+=("$(basename "$d")"); done; fi
elif [ $UNINSTALL -eq 0 ]; then
  echo "→ Downloading $REPO@$REF"
  if command -v git >/dev/null 2>&1; then
    git clone --quiet --depth 1 --branch "$REF" "https://github.com/$REPO.git" "$TMP/repo"
  else
    curl -fsSL "https://github.com/$REPO/archive/refs/heads/$REF.tar.gz" | tar -xz -C "$TMP"
    mv "$TMP"/agent-audit-skills-* "$TMP/repo"
  fi
  SRC="$TMP/repo/skills"
  [ -d "$SRC" ] || { echo "skills/ folder not found in download" >&2; exit 1; }
  if [ ${#SKILLS[@]} -eq 0 ]; then
    for d in "$SRC"/*/; do SKILLS+=("$(basename "$d")"); done
  fi
else
  if [ ${#SKILLS[@]} -eq 0 ]; then
    SKILLS=(project-audit quick-project-scan security-audit database-audit payment-idempotency-audit \
            architecture-review code-quality-audit dependency-audit devops-audit compliance-gap-audit \
            client-readiness-report change-review api-security-audit threat-model multi-tenant-isolation-audit \
            agent-config-audit ai-agent-security-audit performance-audit accessibility-audit remediation-planner \
            audit-to-proposal)
  fi
fi

for agent in "${AGENTS[@]}"; do
  pair="$(dir_for "$agent")" || { echo "Unknown agent: $agent" >&2; exit 1; }
  if [ "$SCOPE" = "global" ]; then target="${pair%%|*}"; else target="${pair##*|}"; fi
  for skill in "${SKILLS[@]}"; do
    if [ $UNINSTALL -eq 1 ]; then
      rm -rf "${target:?}/$skill"
    else
      [ -d "$SRC/$skill" ] || { echo "Unknown skill: $skill" >&2; exit 1; }
      mkdir -p "$target"
      rm -rf "${target:?}/$skill"
      cp -R "$SRC/$skill" "$target/$skill"
    fi
  done
  if [ $UNINSTALL -eq 1 ]; then echo "✓ removed ${#SKILLS[@]} skills from $target ($agent)"
  else echo "✓ installed ${#SKILLS[@]} skills into $target ($agent)"; fi
done

if [ $UNINSTALL -eq 0 ]; then
  echo "Done. Restart your agent, then ask e.g. \"Run a full project audit\"."
fi
exit 0
