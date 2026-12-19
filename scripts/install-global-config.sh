#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
temp_dir=$(mktemp -d)
trap 'command rm -rf "$temp_dir"' EXIT

if [[ -z "${HOME:-}" || ! -d "$HOME" ]]; then
  echo 'HOME must name an existing directory.' >&2
  exit 1
fi

sources=(
  "$repo_root/GLOBAL-AGENTS.md"
  "$repo_root/GLOBAL-CLAUDE.md"
  "$repo_root/GLOBAL-CODEX-HOOKS.json"
)
destinations=(
  "$HOME/.codex/AGENTS.md"
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.codex/hooks.json"
)
labels=(
  'Codex instructions'
  'Claude instructions'
  'Codex hooks'
)

for source in "${sources[@]}"; do
  if [[ ! -f "$source" ]]; then
    echo "Missing tracked source file: $source" >&2
    exit 1
  fi
done

# Keep each host's absolute Codex RTK include instead of copying the example.
agents_dest=${destinations[0]}
rtk_line="@$HOME/.codex/RTK.md"
if [[ -e "$agents_dest" ]]; then
  if [[ -L "$agents_dest" ]]; then
    echo "Refusing to replace symlink: $agents_dest" >&2
    exit 1
  fi
  existing_rtk=$(tail -n 1 "$agents_dest")
  if [[ "$existing_rtk" =~ ^@/.*/\.codex/RTK\.md$ ]]; then
    rtk_line=$existing_rtk
  fi
fi
sed '$d' "${sources[0]}" > "$temp_dir/AGENTS.md"
printf '%s\n' "$rtk_line" >> "$temp_dir/AGENTS.md"
cp "${sources[1]}" "$temp_dir/CLAUDE.md"
cp "${sources[2]}" "$temp_dir/hooks.json"
candidates=(
  "$temp_dir/AGENTS.md"
  "$temp_dir/CLAUDE.md"
  "$temp_dir/hooks.json"
)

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
