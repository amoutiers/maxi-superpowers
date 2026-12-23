#!/usr/bin/env bash
# Instruction-contract coverage for the Maxi implement/x-develop ownership boundary.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
IMPLEMENT="$ROOT/skills/implement/SKILL.md"
DEVELOP="$ROOT/skills/x-develop/SKILL.md"
SESSION="$ROOT/skills/using-maxi/SKILL.md"

fail_contract() {
  echo "FAIL [implement handoff contract]: $1" >&2
  exit 1
}

require_literal() {
  local file="$1" literal="$2" label="$3"
  grep -Fq "$literal" "$file" || fail_contract "$label"
}

assert_grep() {
  local file="$1" pattern="$2" label="$3"
  grep -q "$pattern" "$file" || fail_contract "$label"
}

for file in "$IMPLEMENT" "$DEVELOP"; do
  [ -f "$file" ] || fail_contract "missing $(basename "$(dirname "$file")")/SKILL.md"
done

# implement owns the pipeline paths and terminal status, not incremental execution.
require_literal "$IMPLEMENT" 'Pass the exact canonical `spec.md`, `plan.md`, and `tasks.md` paths to `/maxi:x-develop`.' 'implement does not pass exact artifact paths'
require_literal "$IMPLEMENT" 'Accept only the exact `READY_TO_FINISH` token' 'implement accepts a weaker result'
require_literal "$IMPLEMENT" 'Do not tick task checkboxes in this skill' 'implement still owns incremental checkboxes'
require_literal "$IMPLEMENT" 'Do not dispatch another code review' 'implement still owns a duplicate final review'
require_literal "$IMPLEMENT" 'retain the returned projection lineage and aggregated `Ruling:` lines until branch/worktree completion' 'implement drops returned SDD evidence'
require_literal "$IMPLEMENT" 'invoke `/maxi:finishing-a-development-branch` only after the `done` write is persisted' 'branch finishing is not after done'
require_literal "$SESSION" '## Git Closure' 'session guidance omits the local Git closure trigger'
require_literal "$SESSION" '/maxi:finishing-a-development-branch' 'session closure omits the existing finishing owner'
require_literal "$IMPLEMENT" 'Git outcome: integrated | awaiting decision | deliberately retained | blocked' 'implement report omits the required Git outcome'
require_literal "$IMPLEMENT" 'Scope: exact branch/worktree and local batch' 'implement report omits exact Git scope'
require_literal "$IMPLEMENT" 'Evidence/next action:' 'implement report omits evidence and next action'
assert_grep "$ROOT/skills/implement/SKILL.md" \
  'readiness-contract.sh` `verify`' \
  "implement verifies readiness evidence"
assert_grep "$ROOT/skills/implement/SKILL.md" \
  'before any write or `/maxi:x-develop` dispatch' \
  "readiness verification is pre-write"
require_literal "$IMPLEMENT" '"$maxi_owner_skill" analyze readiness-contract.sh' 'implement does not bind the verifier to its installed snapshot'
assert_grep "$IMPLEMENT" 'canonical absolute.*`readiness_contract`' 'implement does not canonicalize the installed verifier path'
require_literal "$IMPLEMENT" 'regular, non-symlink file' 'implement accepts an unsafe installed verifier'
if [ "$(grep -Fc 'bash "$readiness_contract" verify \' "$IMPLEMENT")" -ne 2 ]; then
  fail_contract 'every implement readiness verification does not use the bound installed verifier'
fi
if grep -Fq 'bash skills/analyze/readiness-contract.sh' "$IMPLEMENT"; then
  fail_contract 'implement retains a project-relative verifier fallback'
fi

if [ "$(grep -Fc '"$analysis_path" "$spec_path" "$plan_path" "$tasks_path" "$project_root"' "$IMPLEMENT")" -ne 2 ]; then
  fail_contract 'every new/resumed verification must pass the explicit project root'
fi
require_literal "$IMPLEMENT" 'Legacy v1 evidence and constitution/ADR changes require a new actual' 'implement may upgrade stale evidence'

# x-develop owns one projection/ledger/review lifecycle and returns before finishing.
require_literal "$DEVELOP" '`project-tasks.sh`' 'x-develop does not create or verify a projection'
require_literal "$DEVELOP" '`reconcile-tasks.sh`' 'x-develop does not reconcile checkboxes'
require_literal "$DEVELOP" '`record-terminal.sh`' 'x-develop does not persist the terminal receipt'
require_literal "$DEVELOP" '`result-contract.sh`' 'x-develop does not validate the terminal result'
require_literal "$DEVELOP" 'Project each selected canonical `TNNN` once in tasks-file order, followed by its canonical checkbox line and the complete mapped plan-task body.' 'ordinary task projection is not universal'
require_literal "$DEVELOP" 'Recover a predecessor only from the validated active-projection pointer.' 'predecessor recovery is not fail closed'
require_literal "$DEVELOP" 'Reconcile the current ledger before every new or resumed dispatch, clearing stale checks for selected tasks without a current completion.' 'resume reconciliation is missing'
require_literal "$DEVELOP" 'Pass the printed canonical absolute projection path verbatim to every upstream SDD helper.' 'canonical projection identity is not preserved'
require_literal "$DEVELOP" 'Change directory to the bound physical Git worktree before every upstream SDD helper call.' 'foreign-cwd binding is missing'
require_literal "$DEVELOP" 'Use upstream SDD without fix-loop overrides.' 'upstream fix loop is still overridden'
require_literal "$DEVELOP" 'final-review-only' 'all-checked final review path is missing'
require_literal "$DEVELOP" 'Intercept immediately before upstream workspace deletion and `/maxi:finishing-a-development-branch`.' 'finish boundary is not intercepted'
require_literal "$DEVELOP" 'Return the projection lineage and aggregated `Ruling:` lines only together with `READY_TO_FINISH`.' 'result evidence contract is missing'
require_literal "$DEVELOP" 'return without a success token' 'blocked result can look successful'
require_literal "$DEVELOP" 'A checkbox alone never acquits a lineage task.' 'lineage can trust a checkbox without predecessor completion'
require_literal "$DEVELOP" 'Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed.' 'x-develop completion grammar does not match upstream'
require_literal "$DEVELOP" 'Reconstruct the canonical projection bytes from the bound spec, plan, tasks, and validated selection/lineage ledgers' 'projection verification can self-attest from stored bytes'
require_literal "$DEVELOP" 'Before any task dispatch, persist the exact initial selected-TNNN set in the ordinary SDD ledger' 'initial task selection is not anchored before dispatch'
require_literal "$DEVELOP" 'A missing, malformed, duplicate, or mismatched selection anchor fails closed.' 'invalid selection anchors can authorize projection reuse'
require_literal "$DEVELOP" "Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger" 'projection bytes are not anchored outside the projection'
require_literal "$DEVELOP" 'Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.' 'structural correction can erase an incomplete anchored task'
require_literal "$DEVELOP" 'Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.' 'ruling evidence is not preserved and hash-bound'
require_literal "$DEVELOP" 'normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes' 'projection does not preserve upstream task-brief extraction'
require_literal "$DEVELOP" 'Before substantive review dispatch, resolve both endpoints to full commit IDs' 'review package endpoints are not normalized before dispatch'
require_literal "$DEVELOP" 'generate the persisted package and a separate candidate with those full IDs, then compare them byte-for-byte before dispatch' 'canonical review package is not verified before dispatch'
require_literal "$DEVELOP" 'including every verdict line, without editing or omitting any response' 'complete native reviewer responses are not preserved'
require_literal "$DEVELOP" 'Before final-review work is dispatched, persist the harness-issued reviewer context' 'reviewer dispatch identity is not persisted before dispatch'
require_literal "$DEVELOP" 'For Codex, first allocate a fresh reviewer for an identity handshake only' 'Codex reviewer handshake is missing'
require_literal "$DEVELOP" 'capture the harness-returned canonical task path, persist it, then dispatch the review through a follow-up to that same reviewer' 'Codex final review does not bind the allocated reviewer'
require_literal "$DEVELOP" 'If the harness exposes no verifiable reviewer context, stop without a success token.' 'missing harness reviewer identity is not fail closed'
require_literal "$DEVELOP" 'A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.' 'final verdict paths do not match upstream review grammar'
require_literal "$IMPLEMENT" '`analysis.md` is the required readiness review of the current design and tasks before code begins.' 'implement does not name the readiness boundary'

if grep -Eq 'replay_contract|marker-bound|legacy compatibility' "$DEVELOP"; then
  fail_contract 'x-develop retains marker-specific projection branching'
fi

# The changed implementation/review boundary must be visible in every Mandatory Sync 5 surface.
for doc in \
  "$ROOT/docs/pipeline-flow.md" \
  "$ROOT/docs/delegation-map.md" \
  "$ROOT/skills/using-maxi/reference.md" \
  "$ROOT/AGENTS.md" \
  "$ROOT/docs/architecture.md"; do
  require_literal "$doc" 'Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors.' "$(basename "$doc") omits versioned full-body projection"
  require_literal "$doc" 'Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping' "$(basename "$doc") omits strict mappings"
  require_literal "$doc" '`--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades.' "$(basename "$doc") omits verification without writes"
  require_literal "$doc" 'fenced Task-like headings never enter native selection or completion maps.' "$(basename "$doc") omits fence-aware native consumption"
  require_literal "$doc" 'READY_TO_FINISH' "$(basename "$doc") omits the terminal receipt gate"
  require_literal "$doc" 'Upstream SDD owns the only whole-branch review' "$(basename "$doc") keeps ambiguous final-review ownership"
  require_literal "$doc" 'Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper.' "$(basename "$doc") omits canonical package preparation before dispatch"
  require_literal "$doc" 'It preserves every complete native review output verbatim, including all verdict lines.' "$(basename "$doc") omits complete native review preservation"
  require_literal "$doc" 'immutable initial task-selection anchor' "$(basename "$doc") omits the selection anchor gate"
  require_literal "$doc" 'Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line.' "$(basename "$doc") omits content-bound completion reuse"
  require_literal "$doc" 'end an ancestor of current HEAD' "$(basename "$doc") omits completion Git ancestry"
  require_literal "$doc" 'Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed.' "$(basename "$doc") omits the upstream completion grammar gate"
  require_literal "$doc" 'A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.' "$(basename "$doc") omits the conditional final-review gate"
  require_literal "$doc" "Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage." "$(basename "$doc") omits the projection-byte anchor gate"
  require_literal "$doc" 'Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.' "$(basename "$doc") omits the anchored-task removal gate"
  require_literal "$doc" 'Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.' "$(basename "$doc") omits the ruling evidence contract"
done

if grep -Fq '**Fresh subagent per dispatch:**' "$DEVELOP" || grep -Fq '**Review loop cap:**' "$DEVELOP"; then
  fail_contract 'obsolete v6.1 fix-loop overrides remain'
fi

implement_ready_line="$(grep -nF 'Accept only the exact `READY_TO_FINISH` token' "$IMPLEMENT" | head -1 | cut -d: -f1)"
implement_done_line="$(grep -nF 'status: implementing' "$IMPLEMENT" | tail -1 | cut -d: -f1)"
implement_finish_line="$(grep -nF 'invoke `/maxi:finishing-a-development-branch` only after the `done` write is persisted' "$IMPLEMENT" | head -1 | cut -d: -f1)"
[ "$implement_ready_line" -lt "$implement_done_line" ] || fail_contract 'done is not gated by READY_TO_FINISH'
[ "$implement_done_line" -lt "$implement_finish_line" ] || fail_contract 'branch finishing can run before done'

echo 'All implement handoff checks passed.'
