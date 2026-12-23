# Delegation Map

This table shows which maxi pipeline skill delegates to which sub-skill, what status the spec must be in before the skill runs, and what status it transitions to on success.

Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added.

## Pipeline Delegation Table

### Forward Pipeline

| maxi skill | Required status | Delegates to | Status transition |
|---|---|---|---|
| `constitution` | — (always runs) | (none — writes `docs/maxi/constitution.md` directly) | — |
| `specify` | constitution exists (no spec status required) | `/maxi:brainstorming`, spec-author, bundled builder check, clarify; plan/review for design validation | owner: `drafting → specified`; destination: `clarified` or `planned` plus verdict |
| `clarify` | `specified` | (none; zero questions on clean scan, up to three independent questions) | `specified → clarified` |
| `plan` | normal: `clarified`; explicit correction: `planned`, `tasked`, `analyzed`, `implementing` | `/maxi:writing-plans`; one Review Focus; coordinator owns review, standalone initial plan reviews once; plan-only returns to owner | `clarified → planned` |
| `review` | current `spec.md` and `plan.md`; direct review request or coordinated pass | dedicated `skills/review/design-reviewer.md` brief with accepted `related_adrs` and one exact terminal verdict | none; writes `reviews/design-review.md` |
| `tasks` | `planned`; current approved `reviews/design-review.md` | (none — extraction from plan.md) | `planned → tasked` |
| `analyze` | `tasked`, `analyzed`, `implementing`, or `done` | (none — reads artifacts, writes and stamps `analysis.md`) | `tasked → analyzed` (once; reruns don't change status) |
| `implement` | `analyzed` or `implementing` (resume), with a current `maxi-readiness-v2` contract | `/maxi:x-develop`, then `/maxi:finishing-a-development-branch` after `done` | `analyzed → implementing`; `READY_TO_FINISH` receipt gate; then `implementing → done` |

The loaded `using-maxi` session skill triggers Git closure for a completed local batch or independent external wait. The current chat owns one decision unless an integration coordinator is explicitly named. `implement` reports one Git outcome with exact branch/worktree and batch, evidence, and next action after its existing finishing call. Authorized maintenance outside Maxi has its own bounded scope and checks; a partial Maxi spec cannot use that route. These outcomes are reporting dispositions, not statuses. Applicable operation authorization remains scoped to its exact batch and does not imply push or publication.

Every newly written `plan.md` carries exactly one `Global Constraints` section containing only applicable durable cross-task constraints from the spec and constitution; transient execution state and individual mutation authority are excluded, while a durable rule requiring fresh authorization is allowed.

Every new or structurally corrected `plan.md` also carries exactly one `Review Focus` section: zero to five justified cases after scanning the spec and task tests, each naming its owning task and test; an empty scan is stated explicitly. Task interfaces, assertions and verification commands stay in their owning task bodies through projection and brief extraction. Requested design destinations and owner-only returns still govern the upstream planning handoff.

The plan owner loads the complete registered installed writing-plans skill before drafting or structural correction; an unavailable skill stops planning.

Maxi operations bind delegated skills and helpers to the loaded owner's physical installed snapshot through [resolve-skill.sh](../skills/using-maxi/resolve-skill.sh); missing bundled instructions stop the handoff. Codex SDD loads [codex-waiting.md](../skills/x-develop/codex-waiting.md): event waits respect platform and communication limits, while silent-child reconciliation uses five-minute elapsed intervals. An unchanged timeout continues the wait without fresh inspection. These runtime adaptations preserve the existing phase and review gates. Helper lookup skips sibling instructions. `implement`, `x-develop` and SDD share one controller that directly dispatches workers and independent reviewers.

Internal `x-adr` records every new ADR's creating spec through a direct `spec` link, or `spec: null` for a standalone ADR, plus its `design_cycle`. A detected change to an accepted ADR linked to the current active spec with a matching `design_cycle` delegates to an agent-proposed active-spec amendment, including after a rollback from `done`: `x-adr` shows the full amended ADR and exact diff and writes only after explicit approval, with no status transition. A `done` rollback increments the cycle, so missing, null, different-cycle, `done`, `parked`, or `cancelled` cases delegate to closed-spec supersession instead. During supersession, `x-adr` replaces the superseded slug with its accepted successor in the active spec's `related_adrs`; that index never retains a superseded ADR.

The 19 Maxi-native skills: 13 user-facing, 2 internal, 1 session, and 3 migration skills. The 10-state FSM remains unchanged. `/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.

Upstream SDD owns the only whole-branch review. Before final-review work, `/maxi:x-develop` persists the immutable initial task-selection anchor in the ordinary SDD ledger. On Codex it allocates a fresh reviewer for an identity handshake, persists the harness-returned canonical task path, then sends the review through a follow-up to that reviewer. Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper. It preserves every complete native review output verbatim, including all verdict lines. It binds that identity, regenerates each review package from a nonempty ancestral Git commit range, and returns `READY_TO_FINISH` only after its hash-bound terminal receipt validates. A completed v1 migration with no selected v2 tasks still needs a fresh review from the recorded original implementation base. `/maxi:implement` owns the sole `done` transition and never dispatches a duplicate review.

Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors. New projections retain the preamble and render each selected TNNN heading, canonical checkbox line, and complete mapped plan-task body in tasks-file order. Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping, bijective with the positive executable plan headings; missing, duplicate, non-positive, unknown, or unmapped entries require owner correction before publication. Plans must end with LF so extraction preserves the final payload line. Closed three-character backtick or tilde fences, optionally indented, normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes. Longer or unclosed delimiters and payload lines that would toggle upstream fence state reject; fenced Task-like headings never enter native selection or completion maps. A validated active v1 projection upgrades only through an ordinary projection call to a new `<slug>-v2-p-<plan12>-t-<tasks12>-sdd.md` successor; its file and ledger remain unchanged. `--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades. Only an unchanged-source v1 upgrade completed by validated ledgers may create an empty successor, which still requires a fresh final review; structural changes that leave no work to reexecute reject.

Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed. Both commit IDs must resolve unambiguously to commits, with base an ancestor of end and end an ancestor of current HEAD; unavailable or detached completion history fails before projection reuse, reconciliation, or terminal success. The accepted annotations are `review clean` or a positive `K parked`, with exactly two seven-hex commit IDs.

A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.

Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line. A changed plan conservatively reexecutes completed tasks; a changed task line reexecutes that task. Older completions cannot override a newer pending selection. Reconciliation clears stale checked boxes for selected incomplete tasks before every dispatch. Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage. Before projection reuse or publication, any upstream `plan-path` marker must contain the physical repository-relative projection path followed by one LF. An absent marker is allowed only for a fresh empty workspace or independently anchored legacy lineage. This shared gate also precedes reconciliation and both terminal consumers; `--verify-only` never writes the marker.

Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.

Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.

The existing final reviewer receives the complete canonical spec and plan, including `Review Focus`. The complete `Declined to judge` output stays in `maxi-final-review.md`; controller dispositions use ordinary `Ruling:` ledger lines, hash-bound by the terminal receipt and returned with lineage.

A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

Design approval uses `maxi-design-review-v1` with exact spec/plan hashes and the same decision-input digest: exact constitution bytes and names/bytes of every direct ADR Markdown file except generated README.md, regardless of status. Owners capture original hashes before reading, review the complete decision-input snapshot, and compare before report/status writes. Candidate-based stamping atomically publishes only after comparing the original supplied digest; failure preserves prior evidence. Tasks and implement resolve verifiers from loaded installed skills, never client fallbacks; legacy evidence requires a new actual review or analysis. Only `DESIGN_REVIEW_VERIFIED` permits extraction, and only `READINESS_VERIFIED` permits new/resumed implementation.

### Fixed Review Boundaries

| Boundary | Successor gate | Owner | Status effect |
|---|---|---|---|
| Design review of current `spec.md` and `plan.md` | Before `tasks` | specify/revise coordinate bounded rounds; standalone initial plan invokes one report-only review; public review is report-only | none |
| readiness review of the current design and tasks | Before implementation | `/maxi:analyze` | `tasked → analyzed` |
| Final implementation review | Before branch finishing | Upstream SDD through `/maxi:x-develop` | `implementing → done` only after `READY_TO_FINISH` |

The design review is bound to the complete exact current `spec.md` and `plan.md` pair; a missing or stale approval stops task extraction without a write. Its dedicated artifact brief treats task `Files` lists as expected primary edits, not implementation allowlists. Mechanical callers, declarations, registrations, fixtures, manifests, generated metadata, and lockfiles are nonblocking unless they expose a requirement, feasibility, architecture, contract, decomposition, ordering, safety, or verification defect that requires the reviewed design to change. Non-draft specification creation binds brainstorming and its unchanged builder prompt to the loaded owner snapshot. Every brainstorming exit returns through the canonical author. One fresh independent read-only builder check reads the authored spec before clarification, asks only material planning questions, and routes corrections through that same author without resetting identity. Draft-only creation and existing-spec revision keep their boundaries. The builder grants no approval, design-review count or successor authorization. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Artifact owners are skill responsibilities executed sequentially in the current agent through their required instructions; skill delegation does not inherently require another agent. The independent design reviewer remains separate. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement.

### Lifecycle Skills

| maxi skill | Required status | Delegates to | Status transition |
|---|---|---|---|
| `board` | any (read-only) | (none — terminal output only) | — |
| `park` | any active status (not `parked`, `cancelled`, `done`) | (none — writes spec.md only) | `<any> → parked` (stores `parked_from:`) |
| `resume` | `parked` | (none — reads `parked_from:`, writes spec.md) | `parked → <parked_from>` (clears `parked_from:`) |
| `cancel` | any active status (not `parked`, `cancelled`, `done`) | (none — writes spec.md only) | `<any> → cancelled` (terminal) |
| `revise` | `clarified` through `implementing`, or `done` | rollback/note owner, affected author/clarify, plan and bounded review | `<any> → <rollback_target>` (authorized target: `clarified`/`planned`/`tasked`/`analyzed`; exceptional `specified` rollback for a source-spec gap) |

### Ingress / Migration Skills

These skills ingest *already-implemented* work, so they may set a terminal/advanced status on spec creation (constitution v1.4.0 ingress clause, [ADR-0011](maxi/adr/0011-migration-ingress-terminal-status.md)). They mark provenance and never alter forward-spec gating.

Brownfield ingress checks committed source before discovery and publication; `source_sha` must resolve to the current commit. Only its named Maxi artifacts may have local changes.

| maxi skill | Required status | Delegates to | Status transition |
|---|---|---|---|
| `migrate-from-speckit` | — (standalone) | (none — runs `migrate.sh`) | creates specs at inferred status (`specified`/`planned`/`tasked`/`done`) |
| `migrate-from-brownfield` | — (standalone) | `/maxi:dispatching-parallel-agents`, `brownfield.sh` | creates specs at `done` with `origin: reverse-engineered` + `source_sha` |
| `migrate-adr` | — (standalone) | `/maxi:dispatching-parallel-agents` | (no spec status — bootstraps `docs/maxi/adr/`) |

### Notes

- `/maxi:analyze` can be rerun at any status from `tasked` onward — it is non-destructive and never modifies source artifacts. Status does not change on subsequent runs.
- `/maxi:implement` resumes from `implementing` if an earlier run was interrupted — the adapter reconciles content-bound Git completions before selecting pending work.
- `/maxi:revise` is the **only skill that makes `status:` go backwards**. It reuses explicit change authorization and leaves downstream artefacts in place.
- The exceptional `specified` rollback is offered only for a demonstrated missing or ambiguous requirement in the source spec; it resumes at `clarify` and never reruns `specify`.
- `/maxi:resume` restores the exact status stored in `parked_from:` — it never asks the user what status to restore to (unless `parked_from:` is missing).
- `/maxi:cancel` is **terminal** — there is no un-cancel path in the pipeline.

## Accessing Superpowers Skills Directly

All vendored superpowers skills are available to Claude under the `maxi:` namespace. You do not need to invoke them manually — the pipeline skills call them automatically — but you can invoke them directly when needed:

| Skill | What it does |
|---|---|
| `/maxi:brainstorming` | Guided design dialogue to explore requirements and constraints |
| `/maxi:writing-plans` | Structured technical planning with file layout and task decomposition |
| `/maxi:executing-plans` | Inline plan execution in the current session, with one final branch review; available directly outside Maxi's governed implementation path |
| `/maxi:writing-skills` | Author new SKILL.md files using TDD (required for all new maxi skills) |
| `/maxi:systematic-debugging` | Root-cause analysis before proposing fixes |
| `/maxi:diagnosing-superpowers` | Diagnose a Superpowers session from its recorded evidence |
| `/maxi:test-driven-development` | Red-green-refactor cycle before writing implementation code |
| `/maxi:verification-before-completion` | Run verification commands before claiming work is done |
| `/maxi:finishing-a-development-branch` | Structured options for merge, PR, or cleanup |
| `/maxi:using-git-worktrees` | Isolated workspace setup for feature work |
| `/maxi:dispatching-parallel-agents` | Spawn independent sub-agents for parallel tasks |
| `/maxi:subagent-driven-development` | Dispatch a fresh implementer per task, then one task review covering spec and quality, followed by one whole-branch final review |
| `/maxi:requesting-code-review` | Verify work meets requirements before merging |
| `/maxi:receiving-code-review` | Process review feedback with technical rigor |
| `/maxi:using-superpowers` | Select and load the applicable upstream skills |

These 15 skills are vendored from [superpowers v7.1.0](https://github.com/obra/superpowers), alongside 19 Maxi-native skills. Imported inline execution does not satisfy Maxi's SDD completion contract. Keep Maxi's independent [design reviewer](../skills/review/design-reviewer.md) even though upstream removed its plan reviewer prompt. Do not hand-edit vendored skills; run `scripts/sync-superpowers.sh` after any version bump.


### Full review delivery in 2.11

Retain full owner coverage. Send one indexed snapshot per reserved pass, inline unless ordered native reads are available before publication. Before stamping, verify the dispatch and verdict directly in the native controller and reviewer journals for that pass. The current adapter supports Codex. Missing proof preserves the reservation, including on resume. Apply the installed SDD branch guard before implementation writes. Verify the Maxi projection before every brief, including cached resumes.
