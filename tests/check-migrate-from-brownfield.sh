#!/usr/bin/env bash
# Tests skills/migrate-from-brownfield/brownfield.sh deterministic surface
# (guard | write-spec | exclude). The skill (SKILL.md) orchestrates agents and
# consent; this script does file-ops only, so only the deterministic parts are
# unit-tested here. Agent-driven discovery/draft/verify is covered by the
# integration tier.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
source "$ROOT/tests/lib/test-helpers.sh"
SCRIPT="$ROOT/skills/migrate-from-brownfield/brownfield.sh"
FIXTURE="$ROOT/tests/fixtures/brownfield-project"
failures=0

assert_executable "$SCRIPT" "brownfield.sh is executable"

init_git_fixture() {
  git -C "$1" init -q
  git -C "$1" config user.name 'Brownfield Test'
  git -C "$1" config user.email 'brownfield@example.invalid'
  git -C "$1" add .
  git -C "$1" commit -qm 'Initial code'
}

# ---------------------------------------------------------------------------
# guard
# ---------------------------------------------------------------------------
# passes when constitution + code present
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cp -r "$FIXTURE/." "$TMP/"
init_git_fixture "$TMP"
if (cd "$TMP" && bash "$SCRIPT" guard >/dev/null 2>&1); then
  echo "OK  [guard: passes with constitution + code]"
else
  echo "FAIL [guard: should pass with constitution + code]" >&2; failures=$((failures+1))
fi

# fails (exit 2) when constitution missing, message points to /maxi:constitution
TMP2=$(mktemp -d)
cp -r "$FIXTURE/." "$TMP2/"; rm -f "$TMP2/docs/maxi/constitution.md"
out=$(cd "$TMP2" && bash "$SCRIPT" guard 2>&1 || true)
rc=$(cd "$TMP2" && { bash "$SCRIPT" guard >/dev/null 2>&1; echo $?; })
rm -rf "$TMP2"
if [[ "$rc" == "2" ]] && echo "$out" | grep -q "maxi:constitution"; then
  echo "OK  [guard: no constitution -> exit 2 + pointer]"
else
  echo "FAIL [guard: expected exit 2 and /maxi:constitution pointer, got rc=$rc]" >&2; failures=$((failures+1))
fi

# fails (exit 3) when no recognized code files
TMP3=$(mktemp -d)
mkdir -p "$TMP3/docs/maxi"; cp "$FIXTURE/docs/maxi/constitution.md" "$TMP3/docs/maxi/"
rc3=$(cd "$TMP3" && { bash "$SCRIPT" guard >/dev/null 2>&1; echo $?; })
rm -rf "$TMP3"
if [[ "$rc3" == "3" ]]; then
  echo "OK  [guard: no code -> exit 3]"
else
  echo "FAIL [guard: expected exit 3 with no code, got rc=$rc3]" >&2; failures=$((failures+1))
fi

# passes on a LARGE nested tree — regression for the grep -q + pipefail SIGPIPE
# false-negative: when find's output exceeds the pipe buffer, grep -q closes the
# pipe on its first match, find dies with SIGPIPE, and pipefail surfaces that as a
# (false) "no code" => exit 3. The 6-file fixture is far too small to trigger it;
# this builds a deep tree whose find output is well over any pipe buffer, with an
# early .rs match so grep -q would close while find is still streaming.
TMP_BIG=$(mktemp -d)
mkdir -p "$TMP_BIG/docs/maxi" "$TMP_BIG/src/a"
cp "$FIXTURE/docs/maxi/constitution.md" "$TMP_BIG/docs/maxi/"
: > "$TMP_BIG/src/a/early.rs"                      # early match for grep -q to latch onto
for d in $(seq 1 50); do
  dir="$TMP_BIG/src/dir_with_a_deliberately_long_name_$d/nested_subdir_with_a_long_name_$d"
  mkdir -p "$dir"
  for f in $(seq 1 60); do : > "$dir/a_reasonably_long_source_file_name_$f.txt"; done
done
init_git_fixture "$TMP_BIG"
rc_big=$(cd "$TMP_BIG" && { bash "$SCRIPT" guard >/dev/null 2>&1; echo $?; })
rm -rf "$TMP_BIG"
if [[ "$rc_big" == "0" ]]; then
  echo "OK  [guard: passes on large nested tree (no SIGPIPE false-negative)]"
else
  echo "FAIL [guard: large tree expected exit 0, got $rc_big]" >&2; failures=$((failures+1))
fi

# ---------------------------------------------------------------------------
# write-spec
# ---------------------------------------------------------------------------
# writes spec with ingress frontmatter, NNNN at write time, Migration Notes
TMP4=$(mktemp -d)
cp -r "$FIXTURE/." "$TMP4/"
init_git_fixture "$TMP4"
BODY=$(mktemp)
printf '# Feature Specification: Billing\n\n- **FR-001**: Issues invoices (src/billing/invoice.js:2)\n' > "$BODY"
sha=$(git -C "$TMP4" rev-parse HEAD)
(cd "$TMP4" && bash "$SCRIPT" write-spec --slug billing --body "$BODY" --sha "$sha" >/dev/null)
new="$TMP4/docs/maxi/specs/0003-billing/spec.md"   # fixture has 0001+0002 -> next is 0003
assert_file_exists "$new" "write-spec: spec written at next NNNN (0003)"
assert_grep "$new" "^status: done$"               "write-spec: status done"
assert_grep "$new" "^design_cycle: 0$"            "write-spec: initial design cycle"
assert_grep "$new" "^origin: reverse-engineered$" "write-spec: origin marker"
assert_grep "$new" "^source_sha: $sha$"       "write-spec: source sha recorded"
assert_grep "$new" "^slug: 0003-billing$"         "write-spec: slug set"
assert_grep "$new" "## Migration Notes"           "write-spec: Migration Notes present"
assert_grep "$new" "plan/tasks/analyze/implement" "write-spec: notes phases not run"
for field in revision writer_context structural_contributors derived_from; do
  assert_not_grep "$new" "^${field}:" "write-spec: no forward ${field} metadata"
done
rm -rf "$TMP4"
rm -f "$BODY"

# ---------------------------------------------------------------------------
# provenance: working files must describe the recorded commit, at both gates.
# ---------------------------------------------------------------------------
TMP_PROVENANCE=$(mktemp -d)
trap 'rm -rf "$TMP" "$TMP_PROVENANCE"' EXIT
printf '# Vetted external draft\n' > "$TMP_PROVENANCE/body.md"

assert_provenance_rejected() {
  local repo="$1" label="$2" sha="$3" out
  if out=$(cd "$repo" && bash "$SCRIPT" guard 2>&1); then
    echo "FAIL [guard: accepts $label]" >&2; failures=$((failures+1))
  elif [[ "$out" != *provenance:* ]]; then
    echo "FAIL [guard: no provenance explanation for $label]" >&2; failures=$((failures+1))
  else
    echo "OK  [guard: rejects $label]"
  fi
  assert_write_rejected "$repo" "$label" "$sha"
}

assert_write_rejected() {
  local repo="$1" label="$2" sha="$3" out
  if out=$(cd "$repo" && bash "$SCRIPT" write-spec --slug rejected --body "$TMP_PROVENANCE/body.md" --sha "$sha" 2>&1); then
    echo "FAIL [write-spec: accepts $label]" >&2; failures=$((failures+1))
  elif [[ "$out" != *provenance:* ]]; then
    echo "FAIL [write-spec: no provenance explanation for $label]" >&2; failures=$((failures+1))
  else
    echo "OK  [write-spec: rejects $label]"
  fi
  if compgen -G "$repo/docs/maxi/specs/*-rejected" >/dev/null; then
    echo "FAIL [write-spec: rejection creates a directory for $label]" >&2; failures=$((failures+1))
  else
    echo "OK  [write-spec: rejection writes nothing for $label]"
  fi
}

for state in unstaged staged untracked cancel-index source-to-artifact maxi-code config; do
  repo="$TMP_PROVENANCE/$state"
  mkdir -p "$repo"; cp -r "$FIXTURE/." "$repo/"
  init_git_fixture "$repo"
  sha=$(git -C "$repo" rev-parse HEAD)
  case "$state" in
    unstaged) printf '\n// changed\n' >> "$repo/src/auth/login.js" ;;
    staged)
      printf '\n// changed\n' >> "$repo/src/auth/login.js"
      git -C "$repo" add src/auth/login.js ;;
    untracked) printf '// new source\n' > "$repo/src/new.js" ;;
    cancel-index)
      printf '\n// staged only\n' >> "$repo/src/auth/login.js"
      git -C "$repo" add src/auth/login.js
      git -C "$repo" show HEAD:src/auth/login.js > "$repo/src/auth/login.js" ;;
    source-to-artifact)
      mkdir -p "$repo/docs/maxi/specs/0004-renamed"
      git -C "$repo" mv src/auth/login.js docs/maxi/specs/0004-renamed/spec.md ;;
    maxi-code) printf '// not an artifact\n' > "$repo/docs/maxi/tool.js" ;;
    config) printf '\n' >> "$repo/package.json" ;;
  esac
  assert_provenance_rejected "$repo" "$state source" "$sha"
done

repo="$TMP_PROVENANCE/no-git"
mkdir -p "$repo"; cp -r "$FIXTURE/." "$repo/"
assert_provenance_rejected "$repo" 'project without Git' cafef00d

git -C "$repo" init -q
assert_provenance_rejected "$repo" 'Git without a commit' cafef00d

repo="$TMP_PROVENANCE/changed-head"
mkdir -p "$repo"; cp -r "$FIXTURE/." "$repo/"
init_git_fixture "$repo"
sha=$(git -C "$repo" rev-parse HEAD)
(cd "$repo" && bash "$SCRIPT" guard >/dev/null)
printf '\n' >> "$repo/package.json"
git -C "$repo" add package.json
git -C "$repo" commit -qm 'Changed source after discovery'
assert_write_rejected "$repo" 'HEAD changed after discovery' "$sha"
assert_write_rejected "$repo" 'unresolvable SHA' cafef00d
blob=$(git -C "$repo" rev-parse HEAD:package.json)
assert_write_rejected "$repo" 'non-commit object' "$blob"

# Newly generated Maxi artifacts may remain uncommitted during adoption.
repo="$TMP_PROVENANCE/artifacts"
mkdir -p "$repo"; cp -r "$FIXTURE/." "$repo/"
init_git_fixture "$repo"
sha=$(git -C "$repo" rev-parse HEAD)
printf '\nUpdated constitution\n' >> "$repo/docs/maxi/constitution.md"
git -C "$repo" add docs/maxi/constitution.md
printf '\nExisting baseline update\n' >> "$repo/docs/maxi/specs/0001-auth/spec.md"
mkdir -p "$repo/docs/maxi/adr" "$repo/docs/maxi/specs/0004-adopted"
printf '# ADR index\n' > "$repo/docs/maxi/adr/README.md"
printf '# Decision\n' > "$repo/docs/maxi/adr/0001-adoption.md"
printf '# Existing migration baseline\n' > "$repo/docs/maxi/specs/0004-adopted/spec.md"
if (cd "$repo" && bash "$SCRIPT" guard >/dev/null && bash "$SCRIPT" write-spec --slug billing --body "$TMP_PROVENANCE/body.md" --sha "$sha" >/dev/null); then
  echo "OK  [provenance: staged, unstaged and new Maxi artifacts allowed]"
else
  echo "FAIL [provenance: Maxi adoption artifacts must not block publication]" >&2; failures=$((failures+1))
fi
assert_file_exists "$repo/docs/maxi/specs/0005-billing/spec.md" 'write-spec: publishes with uncommitted adoption artifacts'

# ---------------------------------------------------------------------------
# exclude (idempotency)
# ---------------------------------------------------------------------------
# path-overlap: candidate fully covered by existing 0001-auth -> exclude
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "auth" --paths "src/auth/login.js")
if [[ "$v" == "exclude" ]]; then echo "OK  [exclude: covered candidate excluded]"; \
  else echo "FAIL [exclude: expected 'exclude', got '$v']" >&2; failures=$((failures+1)); fi

# brand-new boundary (billing) -> keep
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "billing" --paths "src/billing/invoice.js")
if [[ "$v" == "keep" ]]; then echo "OK  [exclude: new candidate kept]"; \
  else echo "FAIL [exclude: expected 'keep', got '$v']" >&2; failures=$((failures+1)); fi

# partial path overlap (auth + billing) -> flag
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "auth-and-billing" --paths "src/auth/login.js,src/billing/invoice.js")
if [[ "$v" == "flag" ]]; then echo "OK  [exclude: partial overlap flagged]"; \
  else echo "FAIL [exclude: expected 'flag', got '$v']" >&2; failures=$((failures+1)); fi

# E1: name token-set fallback — candidate "reporting" matches the ref-less
# 0002-reporting spec by name (no path overlap) -> exclude
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "reporting" --paths "src/reporting/report.js")
if [[ "$v" == "exclude" ]]; then echo "OK  [exclude: name token-set fallback excludes ref-less match]"; \
  else echo "FAIL [exclude: expected 'exclude' via name fallback, got '$v']" >&2; failures=$((failures+1)); fi

# whitespace + empty path fields must not demote a fully-covered candidate to flag
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "auth" --paths "src/auth/login.js, ")
if [[ "$v" == "exclude" ]]; then echo "OK  [exclude: trims whitespace / skips empty path fields]"; \
  else echo "FAIL [exclude: spaced/empty fields expected 'exclude', got '$v']" >&2; failures=$((failures+1)); fi

# directory candidate is covered by file-level refs under it (prefix match)
v=$(cd "$FIXTURE" && bash "$SCRIPT" exclude --name "auth" --paths "src/auth")
if [[ "$v" == "exclude" ]]; then echo "OK  [exclude: directory candidate covered by file refs]"; \
  else echo "FAIL [exclude: dir candidate expected 'exclude', got '$v']" >&2; failures=$((failures+1)); fi

# --- #8: write-spec rejects a non-kebab-case slug (spaces / uppercase) instead of
# creating a malformed NNNN dir + frontmatter that breaks downstream tooling.
TMP_SLUG=$(mktemp -d)
cp -r "$FIXTURE/." "$TMP_SLUG/"
init_git_fixture "$TMP_SLUG"
sha=$(git -C "$TMP_SLUG" rev-parse HEAD)
rc_slug=$(cd "$TMP_SLUG" && { bash "$SCRIPT" write-spec --slug "Bad Slug" --body "$TMP_PROVENANCE/body.md" --sha "$sha" >/dev/null 2>&1; echo $?; })
rm -rf "$TMP_SLUG"
if [[ "$rc_slug" != "0" ]]; then echo "OK  [write-spec: rejects non-kebab-case slug]"; \
  else echo "FAIL [write-spec: should reject slug 'Bad Slug' with nonzero exit, got rc=$rc_slug]" >&2; failures=$((failures+1)); fi

# --- #9: internal spaces in paths are preserved (border-trim only), so a
# spaced-path candidate that exactly matches a spaced-path ref is still excluded
# (idempotency must not silently break on paths that contain spaces).
TMP_SP=$(mktemp -d)
cp -r "$FIXTURE/." "$TMP_SP/"
mkdir -p "$TMP_SP/docs/maxi/specs/0003-spaced"
printf -- '---\nslug: 0003-spaced\norigin: reverse-engineered\n---\n\n- **FR-001**: does X (my dir/page one.js:3)\n' > "$TMP_SP/docs/maxi/specs/0003-spaced/spec.md"
v=$(cd "$TMP_SP" && bash "$SCRIPT" exclude --name "spaced" --paths "my dir/page one.js")
rm -rf "$TMP_SP"
if [[ "$v" == "exclude" ]]; then echo "OK  [exclude: preserves internal spaces (idempotent on spaced paths)]"; \
  else echo "FAIL [exclude: spaced-path candidate expected 'exclude', got '$v']" >&2; failures=$((failures+1)); fi

assert_not_grep "$ROOT/skills/migrate-from-brownfield/SKILL.md" 'bash skills/migrate-from-brownfield/brownfield\.sh' "SKILL.md does not use client-relative helper path"
assert_grep "$ROOT/skills/migrate-from-brownfield/SKILL.md" 'brownfield_script=.*cd -P' "SKILL.md resolves brownfield.sh from loaded skill directory"

summary_and_exit "migrate-from-brownfield checks"
