#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
temp_dir=$(mktemp -d)
trap 'command rm -rf "$temp_dir"' EXIT

if [[ -z "${HOME:-}" || ! -d "$HOME" ]]; then
  echo 'HOME must name an existing directory.' >&2
  exit 1
fi

global_dir="$repo_root/global"
hooks_source="$repo_root/global/GLOBAL-CODEX-HOOKS.json"
codex_rtk="$HOME/.codex/RTK.md"
claude_rtk="$HOME/.claude/RTK.md"

for source in "$hooks_source" "$codex_rtk" "$claude_rtk"; do
  if [[ ! -f "$source" ]]; then
    echo "Missing tracked or host-local source file: $source" >&2
    exit 1
  fi
done

destinations=(
  "$HOME/.codex/AGENTS.md"
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.codex/hooks.json"
)
labels=('Codex instructions' 'Claude instructions' 'Codex hooks')
candidates=(
  "$temp_dir/AGENTS.md"
  "$temp_dir/CLAUDE.md"
  "$temp_dir/hooks.json"
)

mapfile -t codex_sources < <(LC_ALL=C printf '%s\n' "$global_dir"/*-global.md "$global_dir"/*-codex.md | LC_ALL=C sort)
mapfile -t claude_sources < <(LC_ALL=C printf '%s\n' "$global_dir"/*-global.md "$global_dir"/*-claude.md | LC_ALL=C sort)

cat "${codex_sources[@]}" > "${candidates[0]}"
printf '\n' >> "${candidates[0]}"
cat "$codex_rtk" >> "${candidates[0]}"

cat "${claude_sources[@]}" > "${candidates[1]}"
printf '\n' >> "${candidates[1]}"
cat "$claude_rtk" >> "${candidates[1]}"

cp "$hooks_source" "${candidates[2]}"

changes=0
for i in "${!destinations[@]}"; do
  destination=${destinations[$i]}
  candidate=${candidates[$i]}
  if [[ -L "$destination" ]]; then
    echo "Refusing to replace symlink: $destination" >&2
    exit 1
  fi
  if [[ ! -e "$destination" ]] || ! cmp -s "$candidate" "$destination"; then
    changes=1
    printf '\n== %s: %s ==\n' "${labels[$i]}" "$destination"
    if [[ -e "$destination" ]]; then
      diff -u "$destination" "$candidate" || true
    else
      echo '(new file)'
    fi
  fi
done

if [[ "$changes" -eq 0 ]]; then
  echo 'Global files are already up to date.'
  exit 0
fi

if [[ ! -t 0 ]]; then
  echo 'Review the differences above and rerun make install-global from a terminal to install.' >&2
  exit 1
fi
read -r -p 'Install these global files on this host? [y/N] ' answer
if [[ ! "$answer" =~ ^[Yy]([Ee][Ss])?$ ]]; then
  echo 'No files installed.'
  exit 1
fi

for i in "${!destinations[@]}"; do
  install -D -m 644 "${candidates[$i]}" "${destinations[$i]}"
  printf 'Installed %s: %s\n' "${labels[$i]}" "${destinations[$i]}"
done
