# maxi-superpowers — Contributor Guidelines

## Overview

maxi-superpowers vendors 15 skills from superpowers v7.1.0 via git subtree and adds 19 Maxi-native skills: 13 user-facing commands (`constitution`, `specify`, `clarify`, `plan`, `review`, `tasks`, `analyze`, `implement`, `board`, `cancel`, `park`, `resume`, `revise`), 2 internal pipeline skills (`x-adr`, `x-develop`), 1 session skill (`using-maxi`), and 3 migration skills (`migrate-from-speckit`, `migrate-from-brownfield`, `migrate-adr`). The current Maxi host inventory covers Claude Code, Antigravity, Codex App, Codex CLI, Cursor, Devin CLI, Factory Droid, Gemini CLI, GitHub Copilot CLI, Grok Build CLI, Kimi Code, Muse, OpenCode, Pi, Qwen Code, and Hermes Agent. Native qualification remains host-specific.

Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added.

## Git

Local commits are allowed once a coherent change is verified. Never push, merge branches, or create, update, or merge a pull request without explicit user authorization.

## Developing New Skills

All new skills MUST be authored using `superpowers:writing-skills`. Do not hand-write SKILL.md files.

All skills MUST be single-responsibility — see the project Constitution, Principle VI (*Single Responsibility per Skill*). Do not duplicate the principle text here; the constitution is authoritative.

The authoring flow:
1. **brainstorm** — explore intent and design (`superpowers:brainstorming`)
2. **spec** — write the spec (`/maxi:specify`)
3. **plan** — write the implementation plan (`superpowers:writing-plans`, via `/maxi:plan`)
4. **writing-skills** — author/edit the SKILL.md (`superpowers:writing-skills`), which runs its own RED/GREEN/REFACTOR cycle internally

Every newly written `plan.md` carries exactly one `Global Constraints` section containing only applicable durable cross-task constraints from the spec and constitution; transient execution state and individual mutation authority are excluded, while a durable rule requiring fresh authorization is allowed.

Every new or structurally corrected `plan.md` also carries exactly one `Review Focus` section: zero to five justified cases after scanning the spec and task tests, each naming its owning task and test; an empty scan is stated explicitly. Task interfaces, assertions and verification commands stay in their owning task bodies through projection and brief extraction. Requested design destinations and owner-only returns still govern the upstream planning handoff.

The plan owner loads the complete registered installed writing-plans skill before drafting or structural correction; an unavailable skill stops planning.

Maxi operations bind delegated skills and helpers to the loaded owner's physical installed snapshot through `using-maxi/resolve-skill.sh`; missing bundled instructions stop the handoff. Codex SDD loads `x-develop/codex-waiting.md`: event waits respect platform and communication limits, while silent-child reconciliation uses five-minute elapsed intervals. An unchanged timeout continues the wait without fresh inspection. These runtime adaptations preserve the existing phase and review gates. Helper lookup skips sibling instructions. `implement`, `x-develop` and SDD share one controller that directly dispatches workers and independent reviewers.

## Vendored Skills

`skills/` contains a mix of vendored (from superpowers) and maxi-native skills.
- **Do NOT hand-edit vendored skills.** Run `scripts/sync-superpowers.sh` to re-sync.
- **To bump superpowers version:** run `scripts/bump-superpowers.sh <tag>`

## Artifact Convention

Per-project artifacts live at the user's project root:
- `docs/maxi/constitution.md` — project principles
- `docs/maxi/adr/` — Architecture Decision Records (auto-captured, NNNN-slug.md format)
- `docs/maxi/specs/NNNN-slug/` — spec, plan, tasks, analysis per feature

Reverse-engineered specs produced by `migrate-from-brownfield` carry two extra optional frontmatter fields — `origin: reverse-engineered` and `source_sha:` (the commit they were derived from) — and land at `status: done` per the constitution's migration-ingress clause (ADR-0011).

Brownfield ingress checks committed source before discovery and publication; `source_sha` must resolve to the current commit. Only its named Maxi artifacts may have local changes.

Every new ADR records its creating spec through a direct `spec` link containing the full spec slug, or `spec: null` when it is standalone. Existing ADRs are not migrated. `spec.md` frontmatter retains `related_adrs: [...]` as the spec-side index used by review and analysis; obsolete plural ADR fields (`related_specs`, `related_principles`, and `related_requirements`) remain forbidden (ADR-0024).

A detected change to an accepted ADR whose `spec` matches the current active spec and has a matching `design_cycle` triggers an agent-proposed active-spec amendment through internal `x-adr`, including after a rollback from `done`. A `done` rollback increments `design_cycle`, making historical ADRs from prior conceptions ineligible. The full amended ADR and exact diff require explicit approval before writing. Missing or null links, different cycles, and `done`, `parked`, or `cancelled` specs use closed-spec supersession instead. A supersession replaces the old slug with its accepted successor in the active spec's `related_adrs`, so review and analysis never receive a superseded ADR as an applicable input.

## Status Frontmatter

Every `spec.md` has a YAML frontmatter `status:` field and a `design_cycle:` nonnegative integer. New specs start at `0`; `/maxi:revise` increments it only when rolling `done` back into active design.
`drafting | specified | clarified | planned | tasked | analyzed | implementing | done | parked | cancelled`

The 10-state FSM remains unchanged. The three fixed review boundaries are design review after the normal plan write, readiness review in `/maxi:analyze` before implementation, and the upstream SDD final implementation review. `/maxi:review` dispatches `skills/review/design-reviewer.md` with the complete exact current `spec.md`, `plan.md`, and accepted ADRs named by `spec.md`'s `related_adrs`, then publishes reviewed evidence in `reviews/design-review.md` only after one exact terminal verdict; it reserves a pending operation before dispatch. Task `Files` lists are expected primary edits rather than implementation allowlists; mechanical closure is nonblocking unless the reviewed design itself must change. A missing or stale approval stops task extraction before any write. Non-draft specification creation binds brainstorming and its unchanged builder prompt to the loaded owner snapshot. Every brainstorming exit returns through the canonical author. One fresh independent read-only builder check reads the authored spec before clarification, asks only material planning questions, and routes corrections through that same author without resetting identity. Draft-only creation and existing-spec revision keep their boundaries. The builder grants no approval, design-review count or successor authorization. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Artifact owners are skill responsibilities executed sequentially in the current agent through their required instructions; skill delegation does not inherently require another agent. The independent design reviewer remains separate. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement.

A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

Design approval uses `maxi-design-review-v1` with exact spec/plan hashes and the same decision-input digest: exact constitution bytes and names/bytes of every direct ADR Markdown file except generated README.md, regardless of status. Owners capture original hashes before reading, review the complete decision-input snapshot, and compare before report/status writes. Candidate-based stamping atomically publishes only after comparing the original supplied digest; failure preserves prior evidence. Tasks and implement resolve verifiers from loaded installed skills, never client fallbacks; legacy evidence requires a new actual review or analysis. Only `DESIGN_REVIEW_VERIFIED` permits extraction, and only `READINESS_VERIFIED` permits new/resumed implementation.

Upstream SDD owns the only whole-branch review. Before final-review work, internal `x-develop` persists the immutable initial task-selection anchor in the ordinary SDD ledger. On Codex it allocates a fresh reviewer for an identity handshake, persists the harness-returned canonical task path, then sends the review through a follow-up to that reviewer. Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper. It preserves every complete native review output verbatim, including all verdict lines. It also owns immutable task projection, ledger reconciliation, byte-exact Git review packages from nonempty ancestral commit ranges, and the hash-bound terminal receipt. An empty v2 successor after completed v1 migration still needs a fresh review from the recorded original implementation base. It returns `READY_TO_FINISH` only when all evidence validates. `implement` owns the sole `implementing → done` transition and never dispatches a duplicate final review.

The 19 Maxi-native skills remain in place; the 10-state FSM remains unchanged. `/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.

The loaded `using-maxi` session skill triggers Git closure for completed local batches and independent external waits. The current chat owns one decision unless an explicit integration coordinator does. `implement` delegates to the existing Superpowers finishing skill after `done`, then reports the actual Git outcome, exact branch/worktree and batch, evidence, and next action. Explicitly authorized maintenance outside Maxi uses its own bounded scope and checks; an incomplete Maxi spec cannot use it to bypass its gates. Git outcomes are reporting dispositions, not new statuses. Existing operation authorization remains limited to its exact scope and does not imply push or publication.

Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors. New projections retain the preamble and render each selected TNNN heading, canonical checkbox line, and complete mapped plan-task body in tasks-file order. Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping, bijective with the positive executable plan headings; missing, duplicate, non-positive, unknown, or unmapped entries require owner correction before publication. Plans must end with LF so extraction preserves the final payload line. Closed three-character backtick or tilde fences, optionally indented, normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes. Longer or unclosed delimiters and payload lines that would toggle upstream fence state reject; fenced Task-like headings never enter native selection or completion maps. A validated active v1 projection upgrades only through an ordinary projection call to a new `<slug>-v2-p-<plan12>-t-<tasks12>-sdd.md` successor; its file and ledger remain unchanged. `--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades. Only an unchanged-source v1 upgrade completed by validated ledgers may create an empty successor, which still requires a fresh final review; structural changes that leave no work to reexecute reject.

Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed. Both commit IDs must resolve unambiguously to commits, with base an ancestor of end and end an ancestor of current HEAD; unavailable or detached completion history fails before projection reuse, reconciliation, or terminal success. The accepted annotations are `review clean` or a positive `K parked`, with exactly two seven-hex commit IDs.

A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.

Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line. A changed plan conservatively reexecutes completed tasks; a changed task line reexecutes that task. Older completions cannot override a newer pending selection. Reconciliation clears stale checked boxes for selected incomplete tasks before every dispatch. Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage. Before projection reuse or publication, any upstream `plan-path` marker must contain the physical repository-relative projection path followed by one LF. An absent marker is allowed only for a fresh empty workspace or independently anchored legacy lineage. This shared gate also precedes reconciliation and both terminal consumers; `--verify-only` never writes the marker.

Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.

Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.

The existing final reviewer receives the complete canonical spec and plan, including `Review Focus`. The complete `Declined to judge` output stays in `maxi-final-review.md`; controller dispositions use ordinary `Ruling:` ledger lines, hash-bound by the terminal receipt and returned with lineage.

Skills read this to enforce phase gating. Never bypass it.

## Pipeline Documentation — Mandatory Sync

**Any change to the pipeline — new skill, new FSM status, new phase transition, changed gating rule — MUST update all five of these in the same commit:**

1. **`docs/pipeline-flow.md`** — Mermaid diagram, legend, FSM status set diagram, and notes.
2. **`docs/delegation-map.md`** — Forward pipeline table and lifecycle skills table (required status, delegates to, status transition).
3. **`skills/using-maxi/SKILL.md`** — Phase gating table and status state machine string (injected at every session start — stale content misleads agents from turn 0).
4. **`AGENTS.md`** (this file) — Skill count in Overview, status field values in Status Frontmatter, fast-tier descriptions, and integration test list.
5. **`docs/architecture.md`** — maxi-native skill count + breakdown in the layered-architecture overview, and the `skills/` file tree.

**This is not optional.** The 2026-05-24 design review found that `using-maxi` had been injecting a stale phase-gating table for every session after the strict-pipeline decision — because only the skill implementations were updated, not the documentation. The 2026-05-30 brownfield-skill review found `docs/architecture.md` left at a stale skill count for the same reason — it stated the count but was not in this list. That class of bug is prevented by updating all five files atomically.

**Now partly automated:** `check-skill-count.sh` and `check-status-consistency.sh` fail the fast tier if skill counts or the status set drift between docs; `check-artifact-link-convention.sh` guards the duplicated "Artifact reference links" block. Run the `doc-consistency` skill (`.claude/skills/doc-consistency/` or `.agents/skills/doc-consistency/`) before a release for prose-level drift the deterministic checks can't catch.

## Testing

Run `bash tests/run-all.sh` after changes.

**Fast tier** (~2min, no agent runtime, runs by default):
- `check-frontmatter.sh` — every `skills/*/SKILL.md` has valid YAML frontmatter
- `check-sync-invariant.sh` — vendored skills in `skills/` are byte-identical to `vendor/superpowers/skills/`
- `check-spec-fixture.sh` — spec fixture has valid `slug`/`created` fields (the 10-status consistency check now lives in `check-status-consistency.sh`)
- `check-templates.sh`: all 6 maxi templates + 2 fixtures have required fields and body sections, including the single Global Constraints section; checks one Review Focus section
- `check-global-constraints.sh` — fixture-backed durable Global Constraints outcomes and planner guidance remain aligned
- `check-review-boundaries.sh`: fixed review boundaries, owner returns and coordinated destinations remain aligned; checks lean plan guidance
- `check-design-operation.sh` — bounded reservations, continuation, history and atomic publication remain fail-closed
- `check-readiness-contract.sh` — versioned readiness stamping and structural/exact hash verification remain fail-closed
- `check-x-develop-adapter.sh`: complete-body v2 projection, immutable v1 upgrades, fence-aware mapping, verification without writes, content-bound lineage reconciliation, completion Git ancestry, corrected initial-No review recovery, nonempty ancestral review ranges, final-review identity/package validation, and terminal receipts remain fail-closed; checks Review Focus and exact interface/assertion preservation
- `check-implement-handoff.sh` — `implement`/`x-develop` ownership, Git outcome reporting, and Mandatory Sync 5 terminal-gate contracts remain aligned
- `check-runtime-contract.sh`: owner-bound skill resolution uses the same installed snapshot with a co-installed foreign engine and rejects missing, traversing, or symlinked targets
- `check-skills-present.sh` — all 19 maxi-native skills and targeted support files exist
- `check-revise.sh` — completed-spec reopening and change-authorization invariants remain aligned
- `check-migrate-adr.sh` — `migrate-adr` skill/script behaves correctly
- `check-antigravity-plugin.sh`: native metadata, logo, version and project-aware discovery boundary are checked without hook or rule shims
- `check-plugin-manifest.sh` — `.claude-plugin/plugin.json` is valid JSON with required fields
- `check-declarative-harnesses.sh`: Cursor, Kimi, Devin, Gemini, and Muse manifests match `package.json`; Muse declares all 34 skill paths and a symlink-free staged package; Kimi/Gemini bootstrap wiring and Pi gating remain checked
- `check-hermes-plugin.sh`: Hermes registers every skill with its frontmatter description in clone and flattened layouts, injects the short first-turn bootstrap only in Maxi projects, and stays below the 10,000-character limit
- `check-codex-plugin.sh` — `.codex-plugin/plugin.json` (`hooks: {}`), `.agents/plugins/marketplace.json`, and `plugins/maxi` are valid for Codex plugin installation
- `check-hooks.sh`: Claude, Cursor, Copilot, Muse, and Qwen session-start shapes, precedence, complete bootstrap and the `docs/maxi/` gate are checked through both entry points with empty PATH; Windows discovery and exit contracts have structural checks and an optional native regression; the Muse manifest runs the unified hook with Bash; stale wrappers remain absent
- `check-cursor-hooks.sh` — `hooks/hooks-cursor.json` is a valid Cursor `sessionStart` manifest invoking `hooks/session-start`
- `check-vendored-doc.sh` — `VENDORED.md` has required version/date lines (regression guard for `bump-superpowers.sh`)
- `check-sync-script.sh` — `sync-superpowers.sh` copies vendor skills and leaves maxi-native skills untouched
- `check-bump-script.sh` — `_update-vendored-md.sh` correctly updates version and date lines
- `check-migrate-from-speckit.sh` — `migrate-from-speckit` detects `.specify/` and migrates non-destructively
- `check-migrate-from-brownfield.sh`: real Git fixtures verify `brownfield.sh` (guard / write-spec / exclude), committed-source provenance and rejection before publication
- `check-opencode-plugin.sh` — `.opencode/plugins/maxi.js` exports required hooks, has bootstrap caching and conditional injection
- `check-bootstrap-parity.sh` — the `<EXTREMELY_IMPORTANT>` bootstrap preamble is identical across `hooks/session-start`, `.opencode/plugins/maxi.js`, and `.pi/extensions/maxi.ts`
- `check-pi-extension.sh` — `.pi/extensions/maxi.ts` and `package.json` `pi` section are valid (Pi harness packaging)
- `check-integration-harness.sh`: optional Codex integration harness stays runnable on macOS without GNU `timeout`, keeps prompt discovery guarded, verifies one completed JSONL command result read the byte-checked installed skill snapshot, recognizes complete installed Python reads and captured reservations, checks independent builder identities and full event-time canonical reads, guards scripted intent/opt-out answers, and runs the design and upgrade evidence checker regressions
- `integration/test-codex-timeout.sh` — macOS Perl deadline-supervisor regression runs in the fast tier, including material plugin staging and timeout status 124
- `check-doc-consistency-skill.sh` — local doc-consistency skills stay aligned with the Mandatory Sync 5 rule
- `integration/upgrade-cases/test-switch.py` runs the offline 2.10 package switch and rollback with the local v2.10.0 tag.
- `check-release-skill.sh`: release instructions keep the fast-tier/doc-consistency gates, bump and stage all ten plugin manifests, select the canonical plugin by name, and update three marketplaces in commit 2 while preserving Muse's local source
- `check-skill-count.sh` — maxi-native skill count, documented review contracts, and Mandatory Sync 5 durable-plan sentence match the filesystem
- `check-status-consistency.sh` — the 10 FSM statuses are consistent across spec-template, board, and AGENTS.md
- `check-artifact-link-convention.sh` — the duplicated artifact-link block is byte-identical to the canonical fixture
- `check-version-consistency.sh`: the vendor manifest version and superpowers version citations in `README.md`/`docs/architecture.md`/`docs/delegation-map.md` match the `VENDORED.md` pin

**Integration tier** (opt-in, requires authenticated `codex` CLI, ~minutes):
```
bash tests/run-all.sh --integration
```
Runs `tests/integration/run-all.sh`, including installed readiness and initial/revision/boundary design behavior plus the selectable v7 intent, builder, interview opt-out and draft-only cases. Builder accounting is independent of design-review reservations and uses native child-session reads before clarification; changed final spec bytes do not replace the event-time snapshot. The Git closure suite uses isolated external Git fixtures and independent ref/evidence checks. The design and upgrade runners stage byte-checked skills, use external temporary fixtures and runtime homes, retain structured reviewer allocation/follow-up joins and snapshots under `.superpowers/sdd/integration/`, and fail incomplete evidence (including timeout or unknown dispatch schema). The upgrade runner checks a two-task pause/resume and completed-v1 continuation. Deterministic injected review faults are not live-agent proof. Every prompt in `tests/integration/prompts/*.txt` runs in an isolated local Codex marketplace and is checked to assert one completed JSONL command result reads the byte-checked matching skill snapshot.


### Full review delivery in 2.11

Retain full owner coverage. Send one indexed snapshot per reserved pass, inline unless ordered native reads are available before publication. Before stamping, verify the dispatch and verdict directly in the native controller and reviewer journals for that pass. The current adapter supports Codex. Missing proof preserves the reservation, including on resume. Apply the installed SDD branch guard before implementation writes. Verify the Maxi projection before every brief, including cached resumes.
