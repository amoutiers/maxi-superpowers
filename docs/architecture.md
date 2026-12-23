# maxi-superpowers Architecture

Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added.

## Plugin Overview

maxi-superpowers vendors superpowers v7.1.0 and has packaging surfaces for Claude Code, Antigravity, Codex App, Codex CLI, Cursor, Devin CLI, Factory Droid, Gemini CLI, GitHub Copilot CLI, Grok Build CLI, Kimi Code, Muse, OpenCode, Pi, Qwen Code, and Hermes Agent. Native qualification remains host-specific. The plugin has two layers:

1. **Spec-driven pipeline**: 19 Maxi-native skills: 13 user-facing, 2 internal, 1 session, and 3 migration skills. The forward pipeline reads project artifacts and enforces its documented prerequisites; lifecycle and migration skills use only the prerequisites named by their own contracts.
2. **Superpowers implementation engine**: 15 vendored superpowers v7.1.0 skills (`brainstorming`, `writing-plans`, `executing-plans`, `diagnosing-superpowers`, and others) perform delegated work. The 19 Maxi-native skills retain pipeline ownership; imported Native mode is outside Maxi's SDD completion contract.

The result is a reproducible, auditable route from a feature request to shipped code. The loaded `using-maxi` session skill also triggers Git closure for a completed local batch or independent external wait. `implement` delegates to the bundled `/maxi:finishing-a-development-branch` after its `done` write and reports the actual Git disposition with exact scope, evidence, and next action. Explicitly authorized maintenance uses its bounded scope and checks; a partial Maxi spec cannot take that route. Git outcomes are reports, not pipeline statuses.

Maxi operations bind delegated skills and helpers to the loaded owner's physical installed snapshot through [resolve-skill.sh](../skills/using-maxi/resolve-skill.sh); missing bundled instructions stop the handoff. Codex SDD loads [codex-waiting.md](../skills/x-develop/codex-waiting.md): event waits respect platform and communication limits, while silent-child reconciliation uses five-minute elapsed intervals. An unchanged timeout continues the wait without fresh inspection. These runtime adaptations preserve the existing phase and review gates. Helper lookup skips sibling instructions. `implement`, `x-develop` and SDD share one controller that directly dispatches workers and independent reviewers.

Brownfield ingress checks committed source before discovery and publication; `source_sha` must resolve to the current commit. Only its named Maxi artifacts may have local changes.

## Repo Layout

```
maxi-superpowers/
├── .antigravity-plugin/     # Antigravity native manifest (skill discovery, no hooks)
├── .claude-plugin/          # Claude Code plugin manifest (+ marketplace)
├── .codex-plugin/           # Codex plugin manifest (hooks: {}, native skill discovery)
├── .agents/plugins/         # Codex marketplace manifest
├── .cursor-plugin/          # Cursor manifest (skills + hooks path)
├── .devin-plugin/           # Devin CLI metadata-only manifest
├── .kimi-plugin/            # Kimi Code declarative skill/bootstrap manifest
├── .muse-plugin/            # Muse native plugin and local marketplace manifests
├── .hermes-plugin/          # Hermes manifest + gated Python adapter
├── .opencode/               # OpenCode V1/V2 plugin (maxi.js) + INSTALL.md
├── index.js                 # OpenCode package-root re-export
├── .pi/                     # Pi extension (maxi.ts)
├── hooks/                   # Session-start hooks
│   ├── hooks.json           # Claude Code, Copilot CLI and Qwen root manifest (session-start)
│   ├── hooks-cursor.json    # Cursor manifest (sessionStart + additional_context)
│   ├── run-hook.cmd         # Cross-platform polyglot wrapper
│   └── session-start        # Unified hook (env-aware JSON output, gated on docs/maxi/)
├── skills/
│   ├── constitution/        # maxi-native pipeline commands
│   ├── specify/
│   │   └── spec-author.md   # canonical creation/existing-spec owner
│   ├── clarify/
│   ├── plan/                # plan owner and Review Focus template
│   ├── review/              # explicit design-review owner
│   │   ├── design-operation.md # shared destination and two-pass coordination
│   │   ├── design-reviewer.md # dedicated artifact-review brief
│   │   ├── design-contract.sh # candidate-based design stamp/verify
│   │   ├── approval-guard.sh # shared approval path and alias validation
│   │   └── review-inputs.sh # canonical decision-input digest
│   ├── tasks/
│   ├── analyze/
│   │   └── readiness-contract.sh # readiness evidence stamp/verify
│   ├── implement/
│   ├── board/               # maxi-native lifecycle commands
│   ├── park/
│   ├── resume/
│   ├── cancel/
│   ├── revise/
│   ├── x-adr/               # internal ADR creation, amendment, and supersession skill
│   ├── x-develop/           # internal SDD adapter (invoked by implement)
│   │   ├── codex-waiting.md # platform-bounded event waits and timed reconciliation
│   │   ├── project-tasks.sh # immutable TNNN → Task N projection
│   │   ├── projection-headings.awk # version-aware native heading map
│   │   ├── reconcile-tasks.sh # upstream ledger → Maxi checkbox reconciliation
│   │   ├── record-terminal.sh # hash-bound terminal receipt writer
│   │   └── result-contract.sh # READY_TO_FINISH validation gate
│   ├── using-maxi/          # session skill
│   │   ├── skill-resolution.md # bind delegated engine skills and helpers
│   │   └── resolve-skill.sh # resolve within the loaded owner's snapshot
│   ├── migrate-from-speckit/
│   ├── migrate-from-brownfield/
│   ├── migrate-adr/
│   ├── brainstorming/       # vendored from superpowers (do not hand-edit)
│   │   └── builder-check-prompt.md # unchanged bundled read-only check
│   ├── diagnosing-superpowers/
│   ├── writing-plans/
│   ├── executing-plans/
│   ├── writing-skills/
│   ├── systematic-debugging/
│   ├── test-driven-development/
│   ├── verification-before-completion/
│   ├── finishing-a-development-branch/
│   ├── using-git-worktrees/
│   ├── dispatching-parallel-agents/
│   ├── subagent-driven-development/
│   ├── requesting-code-review/
│   ├── receiving-code-review/
│   └── using-superpowers/
│   # Each artifact template lives in its owning skill's directory:
│   #   constitution/constitution-template.md, specify/spec-template.md,
│   #   plan/plan-template.md, tasks/tasks-template.md, x-adr/adr-template.md
├── scripts/
│   ├── _update-vendored-md.sh # VENDORED.md pin updater
│   ├── sync-superpowers.sh  # re-sync vendored skills from vendor/superpowers/
│   └── bump-superpowers.sh  # pull new superpowers tag into vendor/
├── plugins/
│   └── maxi -> ..           # Codex marketplace source path back to this plugin root
├── vendor/
│   └── superpowers/         # git subtree of superpowers upstream
├── tests/
│   ├── run-all.sh
│   ├── check-*.sh           # fast-tier checks (see AGENTS.md for the authoritative list)
│   ├── check-review-boundaries.sh # fixed review-boundary contract
│   ├── integration/         # opt-in integration tier
│   └── fixtures/
├── docs/
│   ├── architecture.md      # this file
│   ├── delegation-map.md    # forward + lifecycle skill tables
│   ├── pipeline-flow.md     # Mermaid diagram + FSM
│   └── maxi/                # per-project artifacts (constitution, adr/, specs/)
├── AGENTS.md                # shared contributor guidelines
├── CLAUDE.md                # Claude Code adapter that imports AGENTS.md
├── GEMINI.md                # Gemini declarative context imports
├── gemini-extension.json    # Gemini CLI extension manifest
├── VENDORED.md              # vendored dependency record
└── package.json
```

Skills that originate from Superpowers are synchronized from `vendor/superpowers/skills/` by `scripts/sync-superpowers.sh`; do not hand-edit them.

## Delegation and Review Boundaries

See [delegation-map.md](delegation-map.md) for the complete mapping and [pipeline-flow.md](pipeline-flow.md) for the status diagram. Summary:

| maxi skill | Delegates to |
|---|---|
| `constitution` | writes directly |
| `specify` | owner-bound `/maxi:brainstorming` and its bundled builder check |
| `clarify` | actual ambiguity scan; zero to three questions per turn, owner-only return |
| `plan` | `/maxi:writing-plans`, then `/maxi:x-adr` for detected architectural choices |
| `review` | dedicated `review/design-reviewer.md`; reserves/publishes only the design-review record |
| `tasks` | extraction from `plan.md` |
| `analyze` | reads artifacts and ADRs, writes and stamps `analysis.md` |
| `implement` | requires a current `maxi-readiness-v2` contract, then `/maxi:x-develop` and `/maxi:x-adr` for returned unplanned rulings |
| `x-develop` | `/maxi:subagent-driven-development` from the bound snapshot |
| `x-adr` | internal ADR creation and active-spec amendment workflow |

Every newly written `plan.md` carries exactly one `Global Constraints` section containing only applicable durable cross-task constraints from the spec and constitution; transient execution state and individual mutation authority are excluded, while a durable rule requiring fresh authorization is allowed.

Every new or structurally corrected `plan.md` also carries exactly one `Review Focus` section: zero to five justified cases after scanning the spec and task tests, each naming its owning task and test; an empty scan is stated explicitly. Task interfaces, assertions and verification commands stay in their owning task bodies through projection and brief extraction. Requested design destinations and owner-only returns still govern the upstream planning handoff.

The plan owner loads the complete registered installed writing-plans skill before drafting or structural correction; an unavailable skill stops planning.

The 10-state FSM remains unchanged. The three fixed review boundaries are design review after the normal plan write, readiness review in `/maxi:analyze` before implementation, and the upstream SDD final implementation review. They are gates, not statuses or automatic phase transitions.

A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

Design approval uses `maxi-design-review-v1` with exact spec/plan hashes and the same decision-input digest: exact constitution bytes and names/bytes of every direct ADR Markdown file except generated README.md, regardless of status. Owners capture original hashes before reading, review the complete decision-input snapshot, and compare before report/status writes. Candidate-based stamping atomically publishes only after comparing the original supplied digest; failure preserves prior evidence. Tasks and implement resolve verifiers from loaded installed skills, never client fallbacks; legacy evidence requires a new actual review or analysis. Only `DESIGN_REVIEW_VERIFIED` permits extraction, and only `READINESS_VERIFIED` permits new/resumed implementation.

The public `/maxi:review` command dispatches `review/design-reviewer.md` with the complete exact current `spec.md`, `plan.md`, and accepted ADRs named by `spec.md`'s `related_adrs`. It reserves the pending report before dispatch and publishes reviewed evidence bound to the spec/plan pair only after one exact terminal verdict. Task `Files` lists are expected primary edits rather than implementation allowlists; mechanical closure does not block unless the design must change. `/maxi:tasks` stops before any write if that approval is missing or stale. Non-draft specification creation binds brainstorming and its unchanged builder prompt to the loaded owner snapshot. Every brainstorming exit returns through the canonical author. One fresh independent read-only builder check reads the authored spec before clarification, asks only material planning questions, and routes corrections through that same author without resetting identity. Draft-only creation and existing-spec revision keep their boundaries. The builder grants no approval, design-review count or successor authorization. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Artifact owners are skill responsibilities executed sequentially in the current agent through their required instructions; skill delegation does not inherently require another agent. The independent design reviewer remains separate. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement.

`/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.

Upstream SDD owns the only whole-branch review. Before final-review work, `x-develop` persists the immutable initial task-selection anchor in the ordinary SDD ledger. On Codex it allocates a fresh reviewer for an identity handshake, persists the harness-returned canonical task path, then sends the review through a follow-up to that reviewer. Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper. It preserves every complete native review output verbatim, including all verdict lines. It adapts canonical Maxi tasks into an immutable SDD projection, reconciles exact ledger completions, binds the reviewer identity, regenerates review packages from nonempty ancestral Git commit ranges, and returns `READY_TO_FINISH` only after the hash-bound receipt validates. A completed v1 migration with no selected v2 tasks still needs a fresh review from the recorded original implementation base. `implement` is the sole owner of the later `done` write and does not dispatch a second final review.

Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors. New projections retain the preamble and render each selected TNNN heading, canonical checkbox line, and complete mapped plan-task body in tasks-file order. Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping, bijective with the positive executable plan headings; missing, duplicate, non-positive, unknown, or unmapped entries require owner correction before publication. Plans must end with LF so extraction preserves the final payload line. Closed three-character backtick or tilde fences, optionally indented, normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes. Longer or unclosed delimiters and payload lines that would toggle upstream fence state reject; fenced Task-like headings never enter native selection or completion maps. A validated active v1 projection upgrades only through an ordinary projection call to a new `<slug>-v2-p-<plan12>-t-<tasks12>-sdd.md` successor; its file and ledger remain unchanged. `--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades. Only an unchanged-source v1 upgrade completed by validated ledgers may create an empty successor, which still requires a fresh final review; structural changes that leave no work to reexecute reject.

Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed. Both commit IDs must resolve unambiguously to commits, with base an ancestor of end and end an ancestor of current HEAD; unavailable or detached completion history fails before projection reuse, reconciliation, or terminal success. The accepted annotations are `review clean` or a positive `K parked`, with exactly two seven-hex commit IDs.

A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.

Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line. A changed plan conservatively reexecutes completed tasks; a changed task line reexecutes that task. Older completions cannot override a newer pending selection. Reconciliation clears stale checked boxes for selected incomplete tasks before every dispatch. Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage. Before projection reuse or publication, any upstream `plan-path` marker must contain the physical repository-relative projection path followed by one LF. An absent marker is allowed only for a fresh empty workspace or independently anchored legacy lineage. This shared gate also precedes reconciliation and both terminal consumers; `--verify-only` never writes the marker. Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged. Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.

The existing final reviewer receives the complete canonical spec and plan, including `Review Focus`. The complete `Declined to judge` output stays in `maxi-final-review.md`; controller dispositions use ordinary `Ruling:` ledger lines, hash-bound by the terminal receipt and returned with lineage.

## Architecture Decision Records

ADRs live in each user's project under `docs/maxi/adr/`. Every new ADR records its creating spec through a direct `spec` link, or `spec: null` when standalone, plus its `design_cycle`; `related_adrs` remains the spec-side review and analysis index of current accepted ADRs. A detected change to an accepted ADR whose `spec` matches the current active spec and has a matching `design_cycle` invokes an agent-proposed active-spec amendment through internal `x-adr`, including after a rollback from `done`. It shows the full amended ADR and exact diff and writes only after explicit approval. A `done` rollback increments the cycle, so existing ADRs from earlier conceptions, missing or null links, and `done`, `parked`, or `cancelled` specs use closed-spec supersession instead. Supersession replaces the old slug in that active index with the accepted successor while the ADR links preserve the history. `/maxi:analyze` includes the ADR-alignment pass for missing decisions, constitution conflicts, stale links, and cyclic supersession chains.

## Phase Gating

Every `spec.md` carries this status progression:

```
drafting → specified → clarified → planned → tasked → analyzed → implementing → done
```

Skills stop when a spec is behind their prerequisite, and avoid accidental ordinary re-runs when it is ahead. `plan` and `tasks` accept explicit correction requests only in their documented correction modes. Spec frontmatter is the single source of truth for pipeline position; `related_adrs` records accepted ADRs for review and analysis, while each new ADR's scalar `spec` field records its creating spec for amendment eligibility.

### Strict Pipeline Philosophy

Each phase has one responsibility and remains mandatory in order. There is no skip path for forward development. Migration and reverse-engineering ingress can create artifacts at an appropriate later status because they document pre-existing work; from that point, the ordinary forward pipeline is strict.

## Vendoring Mechanics

superpowers is vendored as a git subtree at `vendor/superpowers/`:

```bash
# Current pin: v7.1.0 (see VENDORED.md)
bash scripts/bump-superpowers.sh <new-tag>
bash scripts/sync-superpowers.sh
```

`sync-superpowers.sh` copies the pinned upstream skills; `bump-superpowers.sh` and `_update-vendored-md.sh` own the `VENDORED.md` pin update. `check-sync-invariant.sh` rejects a divergence between the vendored tree and copied skills.

## Harness Strategy

Maxi's sixteen-host inventory is addressed through executable adapters, declarative manifests, native discovery, or marketplace-only distribution. [ADR-0031](maxi/adr/0031-align-superpowers-v6-4-model.md) records the earlier v6.4 adaptation; the current import is v7.1.0. The OpenCode V2 adapter uses its native skill and context hooks. Muse packaging and Qwen's Claude marketplace conversion are integrated, with native limits recorded below:

| Harness | Mechanism |
|---|---|
| Claude Code | `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`; root `hooks/hooks.json` runs the gated unified `hooks/session-start` |
| Antigravity | Native `.antigravity-plugin/plugin.json`; skill discovery reaches the project-aware `using-maxi` bootstrap without a session-start hook |
| Codex App | `.agents/plugins/marketplace.json` resolves `plugins/maxi` to `.codex-plugin/plugin.json`; native skill discovery with `hooks: {}` |
| Codex CLI | Same `.agents/plugins/marketplace.json` → `plugins/maxi` → `.codex-plugin/plugin.json` path as Codex App; native skill discovery, no SessionStart hook |
| Cursor | `.cursor-plugin/plugin.json` points to `skills/` and `hooks/hooks-cursor.json`, which runs the gated `hooks/session-start` |
| Devin CLI | `.devin-plugin/plugin.json` is metadata-only; it declares no skills, hooks, commands, or bootstrap field |
| Factory Droid | Marketplace-only distribution path; no dedicated Maxi root manifest or runtime adapter in this repository |
| Gemini CLI | `gemini-extension.json` loads `GEMINI.md`, which imports `using-maxi` and the Gemini tool mapping declaratively |
| GitHub Copilot CLI | Marketplace-only distribution path; the installed root uses `hooks/hooks.json` and the `COPILOT_CLI` branch of `hooks/session-start` |
| Grok Build CLI | Marketplace-only distribution path; no dedicated Maxi root manifest or runtime adapter in this repository |
| Kimi Code | `.kimi-plugin/plugin.json` exposes `skills/`, loads `using-maxi` through `sessionStart.skill`, and carries the Kimi tool mapping inline |
| Muse | `.muse-plugin/plugin.json` declares all 34 skills and a Bash `SessionStart` hook; the local `./` marketplace remains unqualified on the available plugin-disabled binaries |
| OpenCode | `package.json` points to root `index.js`, which re-exports `.opencode/plugins/maxi.js`; V1 and V2 inject into root sessions whose project has `docs/maxi/`, and V2 registers all 34 skills with native paths |
| Pi | `package.json` `pi` section loads `.pi/extensions/maxi.ts`, which gates first-session and post-compaction injection on `docs/maxi/` |
| Qwen Code | A separate Claude marketplace root converts the unchanged Maxi source under `plugins/maxi`; `hooks/hooks.json` loads the gated Bash hook |
| Hermes Agent | `.hermes-plugin/plugin.yaml` loads `.hermes-plugin/__init__.py`; the adapter registers every skill and injects a short first-turn bootstrap only when `docs/maxi/` exists |

Gemini and Kimi are declarative bootstrap surfaces: their manifests cannot inspect the current working directory before loading `GEMINI.md` or `using-maxi`, so installation may expose that bootstrap outside Maxi projects. All executable adapters retain the `docs/maxi/` gate.

Hermes keeps the injected context below its 10,000-character limit by directing its native loader to `skill_view("maxi:using-maxi")` and adding only the Hermes tool mapping. Hermes has no post-compaction hook; after a sufficiently long session compacts away the first-turn bootstrap, start a fresh session to restore it.

Hook ownership:

- `hooks/hooks.json`: root manifest for Claude Code, and the shared marketplace hook path used by GitHub Copilot CLI and Qwen. Runs the unified `hooks/session-start`.
- `hooks/hooks-cursor.json`: Cursor manifest (Cursor `sessionStart` event, `additional_context` snake_case). Runs the unified `hooks/session-start`.
- `hooks/session-start`: the single env-aware hook. Detects `CURSOR_PLUGIN_ROOT` (`additional_context`), then `MUSE_PLUGIN_ROOT`, `QWEN_PROJECT_DIR`, or `CLAUDE_PLUGIN_ROOT` without `COPILOT_CLI` (`hookSpecificOutput.additionalContext`), and falls back to top-level `additionalContext`. Gated on `docs/maxi/` (silent outside a maxi project).
- `hooks/run-hook.cmd`: cross-platform polyglot wrapper for the hook scripts.

The package is validated by the fast tier (`check-antigravity-plugin.sh`, `check-plugin-manifest.sh`, `check-declarative-harnesses.sh`, `check-hermes-plugin.sh`, `check-codex-plugin.sh`, `check-hooks.sh`, `check-cursor-hooks.sh`, `check-opencode-plugin.sh`, `check-bootstrap-parity.sh`, `check-pi-extension.sh`). The bootstrap preamble is identical across the bash hook, the OpenCode plugin, and the Pi extension (parity-guarded).

Source identities, actual installed-agent results and host-specific limits are recorded in the [October 2026 local qualification report](superpowers/qualification/2026-10-17-superpowers-7-adaptation.md). Package validation, deterministic adapter checks and native conversation behavior remain separate evidence.

## Design Decisions

### Strict pipeline — no skips (2026-05-24)

**Decision:** Every pipeline phase is mandatory. No phase may be bypassed, even with a warning.

**Context:** An earlier version allowed two skips: `/maxi:plan` accepted `specified` (skipping clarify, with warning), and `/maxi:implement` accepted `tasked` (skipping analyze, with warning). This created an undocumented asymmetry — only `clarify` and `analyze` were skippable, with no written rationale. The phrase "Nothing skips the queue" in this document was contradicted in practice.

**Alternatives considered:**
- *Status quo + docs*: document the asymmetry as "raffinement vs structurel" rule. Rejected because it justifies the symptom rather than fixing the design.
- *Extend skippability to `tasks`*: apply the same "derivable from plan.md" logic. Rejected because it weakens the pipeline further.
- *Per-project mandatory flags*: constitution declares which phases are mandatory per project. Rejected as over-engineering for a marginal gain.

**Rationale:** If a skill exists as a separate pipeline phase, its responsibility is worth enforcing. The "skip-with-warning" pattern is a code smell — it delegates a design decision to the user at runtime. A strict pipeline makes the discipline explicit and non-negotiable.

**Consequences:**
- Specs at status `drafting` or `specified` must pass through the full remaining pipeline from that status.
- `/maxi:migrate-from-speckit` is an **explicit exception**: it infers status from pre-existing spec-kit artefacts (`planned`, `tasked`, `done`). Trust is delegated to the spec-kit history. From the inferred status forward, the strict pipeline applies without exception.
- Migrated specs with status above `specified` have a `## Migration Notes` section appended, documenting which maxi pipeline phases were not run. This section is informational — it records provenance, not a mandate to re-run phases.


### Full review delivery in 2.11

Retain full owner coverage. Send one indexed snapshot per reserved pass, inline unless ordered native reads are available before publication. Before stamping, verify the dispatch and verdict directly in the native controller and reviewer journals for that pass. The current adapter supports Codex. Missing proof preserves the reservation, including on resume. Apply the installed SDD branch guard before implementation writes. Verify the Maxi projection before every brief, including cached resumes.
