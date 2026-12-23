#!/usr/bin/env bash
# Exercise snapshot selection against a co-installed foreign engine.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
source "$ROOT/tests/lib/test-helpers.sh"
RESOLVER="$ROOT/skills/using-maxi/resolve-skill.sh"
assert_file_exists "$RESOLVER" "installed skill resolver"
if [ ! -f "$RESOLVER" ]; then summary_and_exit "runtime contract checks"; fi

TMP="$(mktemp -d)"
TMP="$(cd -P "$TMP" && pwd)"
trap 'rm -rf "$TMP"' EXIT
SNAPSHOT="$TMP/installed Maxi/skills"
FOREIGN="$TMP/standalone Superpowers/skills"
mkdir -p "$SNAPSHOT/plan" "$FOREIGN/subagent-driven-development"
printf 'Maxi owner\n' > "$SNAPSHOT/plan/SKILL.md"
printf 'Foreign engine\n' > "$FOREIGN/subagent-driven-development/SKILL.md"

mkdir -p "$SNAPSHOT/using-maxi"
cp -R "$ROOT/skills/using-maxi/." "$SNAPSHOT/using-maxi/"
for bundled in "$ROOT"/vendor/superpowers/skills/*; do cp -R "$bundled" "$SNAPSHOT/"; done
RESOLVER="$SNAPSHOT/using-maxi/resolve-skill.sh"

for skill in brainstorming writing-plans subagent-driven-development finishing-a-development-branch; do
  mkdir -p "$SNAPSHOT/$skill"

  actual="$(bash "$RESOLVER" "$SNAPSHOT/plan/SKILL.md" "$skill")"
  if [ "$actual" != "$SNAPSHOT/$skill/SKILL.md" ]; then
    echo "FAIL [same snapshot]: $skill resolved to $actual" >&2
    failures=$((failures + 1))
  else
    echo "OK  [same snapshot]: $skill"
  fi
done

reject() {
  local label="$1"
  shift
  if bash "$RESOLVER" "$@" > "$TMP/stdout" 2> "$TMP/stderr"; then
    echo "FAIL [$label]: resolver accepted invalid input" >&2
    failures=$((failures + 1))
  elif [ -s "$TMP/stdout" ]; then
    echo "FAIL [$label]: failed resolution emitted a usable path" >&2
    failures=$((failures + 1))
  else
    echo "OK  [$label]"
  fi
}

mv "$SNAPSHOT/subagent-driven-development/scripts/sdd-repo" "$TMP/sdd-repo"
reject "missing transitive helper" "$SNAPSHOT/plan/SKILL.md" subagent-driven-development
printf 'substituted' > "$SNAPSHOT/subagent-driven-development/scripts/sdd-repo"
reject "changed transitive helper" "$SNAPSHOT/plan/SKILL.md" subagent-driven-development
mv "$TMP/sdd-repo" "$SNAPSHOT/subagent-driven-development/scripts/sdd-repo"
rm "$SNAPSHOT/subagent-driven-development/SKILL.md"
reject "missing bundled skill cannot fall back to co-installed engine" "$SNAPSHOT/plan/SKILL.md" subagent-driven-development
ln -s "$FOREIGN/subagent-driven-development/SKILL.md" "$SNAPSHOT/subagent-driven-development/SKILL.md"
reject "foreign skill file symlink" "$SNAPSHOT/plan/SKILL.md" subagent-driven-development
rm "$SNAPSHOT/subagent-driven-development/SKILL.md"
mv "$SNAPSHOT/subagent-driven-development" "$TMP/removed"
ln -s "$FOREIGN/subagent-driven-development" "$SNAPSHOT/subagent-driven-development"
reject "foreign skill directory symlink" "$SNAPSHOT/plan/SKILL.md" subagent-driven-development
unlink "$SNAPSHOT/subagent-driven-development"
cp -R "$ROOT/skills/subagent-driven-development" "$SNAPSHOT/"
reject "missing loaded owner" "$SNAPSHOT/missing/SKILL.md" writing-plans
reject "relative owner" skills/plan/SKILL.md writing-plans
reject "path traversal" "$SNAPSHOT/plan/SKILL.md" ../standalone
reject "absolute skill name" "$SNAPSHOT/plan/SKILL.md" "$FOREIGN/subagent-driven-development"
reject "missing arguments"

for binding in tasks/review/design-contract.sh implement/analyze/readiness-contract.sh specify/review/design-operation.md; do
  owner="$SNAPSHOT/${binding%%/*}/SKILL.md"
  relative="${binding#*/}"
  name="${relative%%/*}"
  file="${relative#*/}"
  mkdir -p "${owner%/*}" "$SNAPSHOT/$name"
  touch "$owner" "$SNAPSHOT/$name/SKILL.md" "$SNAPSHOT/$relative"
  actual="$(bash "$RESOLVER" "$owner" "$name" "$file")"
  [ "$actual" = "$SNAPSHOT/$relative" ] || exit 1
  reject traversal "$owner" "$name" "../$relative"
  reject wrong-owner "$SNAPSHOT/plan/SKILL.md" "$name" "$file"
  reject missing-owner "$SNAPSHOT/absent/SKILL.md" "$name" "$file"
  reject empty-helper "$owner" "$name" ""
  rm "$SNAPSHOT/$relative"
  reject missing-helper "$owner" "$name" "$file"
  ln -s "$FOREIGN/subagent-driven-development/SKILL.md" "$SNAPSHOT/$relative"
  reject linked-helper "$owner" "$name" "$file"
  unlink "$SNAPSHOT/$relative"
done
reject foreign-owner "$FOREIGN/subagent-driven-development/SKILL.md" writing-plans
ln -s "$SNAPSHOT/tasks" "$SNAPSHOT/alias"
reject linked-owner "$SNAPSHOT/alias/SKILL.md" review

# The real installed support comes from the resolved bundled brainstorming owner.
mkdir -p "$SNAPSHOT/specify"
cp "$ROOT/skills/specify/SKILL.md" "$SNAPSHOT/specify/SKILL.md"
cp "$ROOT/skills/brainstorming/builder-check-prompt.md" "$SNAPSHOT/brainstorming/builder-check-prompt.md"
brainstorming="$(bash "$RESOLVER" "$SNAPSHOT/specify/SKILL.md" brainstorming)"
assert_files_equal "${brainstorming%/SKILL.md}/builder-check-prompt.md" \
  "$ROOT/vendor/superpowers/skills/brainstorming/builder-check-prompt.md" \
  "installed builder prompt retains exact upstream bytes"
assert_grep "$ROOT/skills/specify/SKILL.md" 'cd -P.*dirname.*brainstorming' "prompt directory derives from resolved brainstorming"
assert_grep "$ROOT/skills/specify/SKILL.md" 'Missing or unsafe.*builder.*stops' "unsafe builder support cannot fall back"

assert_grep "$ROOT/skills/specify/SKILL.md" 'builder itself.*complete bound prompt.*installed path' "builder independently reads its bound installed prompt"

summary_and_exit "runtime contract checks"
