#!/usr/bin/env bash
# Resolve a delegated skill beside the owner actually loaded by the harness.
set -euo pipefail

die() { echo "ERROR: $*" >&2; exit 1; }
[ "$#" -eq 2 ] || [ "$#" -eq 3 ] || die 'usage: resolve-skill.sh ABSOLUTE_OWNER_SKILL.md SKILL_NAME [HELPER]'
owner="$1"
name="$2"
case "$owner" in /*/SKILL.md) ;; *) die 'owner must be an absolute SKILL.md path';; esac
[[ "$name" =~ ^[a-z][a-z0-9-]*$ ]] || die 'invalid skill name'
[ -f "$owner" ] && [ ! -L "$owner" ] || die 'loaded owner is missing or symlinked'
owner_dir="${owner%/SKILL.md}"
[ "$(cd -P "$owner_dir" && pwd)" = "$owner_dir" ] || die 'owner path must be physical'
skills_root="${owner_dir%/*}"
[ "$(cd -P "$skills_root/using-maxi" && pwd)" = "$skills_root/using-maxi" ] || die 'unsafe resolver directory'
[ "$0" -ef "$skills_root/using-maxi/resolve-skill.sh" ] && [ ! -L "$skills_root/using-maxi/resolve-skill.sh" ] || die 'foreign resolver'
target="$skills_root/$name/SKILL.md"
[ -f "$target" ] && [ -r "$target" ] && [ ! -L "$target" ] || die "bundled skill unavailable: $name"
[ "$(cd -P "$skills_root/$name" && pwd)" = "$skills_root/$name" ] || die 'skill directory leaves its snapshot'
if [ "$#" -eq 2 ]; then
  verifier="$skills_root/using-maxi/package.py"
  [ -f "$verifier" ] && [ ! -L "$verifier" ] || die 'missing installed package verifier'
  python3 -I "$verifier" || die 'invalid installed dependencies'
fi
if [ "$#" -eq 3 ]; then
  case "${owner_dir##*/}/$name/$3" in
    tasks/review/design-contract.sh|implement/analyze/readiness-contract.sh|specify/review/design-operation.md) ;;
    *) die 'unsupported helper for this owner' ;;
  esac
  target="$skills_root/$name/$3"
  [ -f "$target" ] && [ -r "$target" ] && [ ! -L "$target" ] || die 'unsafe or missing helper'
fi
printf '%s\n' "$target"
