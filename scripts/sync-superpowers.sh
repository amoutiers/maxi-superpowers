#!/usr/bin/env bash
# Sync vendored superpowers skills into skills/; only overwrites vendored skills. Any maxi-native skills in skills/ (not present in vendor/superpowers/skills/) are left untouched.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
VENDOR_DIR="$ROOT/vendor/superpowers"
SRC="$VENDOR_DIR/skills"
DST="$ROOT/skills"

if [ ! -d "$SRC" ]; then
  echo "ERROR: $SRC does not exist — run 'git subtree add' first" >&2
  exit 1
fi

shopt -s nullglob

SYNCED_LIST="$VENDOR_DIR/.synced-skills"

# Remove orphaned vendored skills (skills that were synced before but no longer exist upstream)
previously_synced=()
if [ -f "$SYNCED_LIST" ]; then
  while IFS= read -r orphan || [ -n "$orphan" ]; do
    [ -z "$orphan" ] && continue
    if [[ ! "$orphan" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
      echo "ERROR: unsafe synced skill name: $orphan" >&2
      exit 1
    fi
    if [ "${#previously_synced[@]}" -gt 0 ]; then
      for seen in "${previously_synced[@]}"; do
        if [ "$seen" = "$orphan" ]; then
          echo "ERROR: duplicate synced skill name: $orphan" >&2
          exit 1
        fi
      done
    fi
    previously_synced+=("$orphan")
  done < "$SYNCED_LIST"
fi

if [ "${#previously_synced[@]}" -gt 0 ]; then
  for orphan in "${previously_synced[@]}"; do
    if [ ! -d "$SRC/$orphan" ] && [ -d "$DST/$orphan" ]; then
      echo "Removing orphaned vendored skill: $orphan"
      rm -rf "$DST/$orphan"
    fi
  done
fi

synced=0
synced_names=()
for skill_dir in "$SRC"/*/; do
  name=$(basename "$skill_dir")
  [ -n "$name" ] || { echo "ERROR: empty skill name from '$skill_dir'" >&2; exit 1; }
  rm -rf "$DST/$name"
  cp -r "$skill_dir" "$DST/$name"
  synced=$((synced + 1))
  synced_names+=("$name")
done

if [ "$synced" -eq 0 ]; then
  echo "WARNING: 0 skills synced — check that vendor/superpowers/skills/ is populated" >&2
  exit 1
fi

# Update synced skills list for next run
printf '%s\n' "${synced_names[@]}" > "$SYNCED_LIST"

echo "Synced $synced skills from vendor/superpowers into skills/"

if [ -f "$DST/using-maxi/package.py" ]; then
  cp "$VENDOR_DIR/LICENSE" "$DST/using-maxi/LICENSE.superpowers"
  python3 -I "$DST/using-maxi/package.py" generate
  python3 -I "$DST/using-maxi/package.py"
fi
