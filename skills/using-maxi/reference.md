# using-maxi — Reference Detail

Loaded on demand. The session-injected `SKILL.md` carries the turn-0 essentials (pipeline,
status machine, phase gating, Git closure, key rules); this file holds the fuller contractual
detail that does not need to be in every session's turn-0 context.

## Artifact Locations

Per-project artifacts:

```
docs/
└── maxi/
    ├── constitution.md          # project principles (mandatory before any spec work)
    ├── adr/                     # Architecture Decision Records (auto-captured)
    │   ├── README.md            # auto-maintained index
    │   └── NNNN-slug.md
    └── specs/
        └── NNNN-feature-slug/
            ├── spec.md          # status/updated/slug in YAML frontmatter
            ├── plan.md
            ├── reviews/
            │   └── design-review.md # explicit design review of spec.md and plan.md
            ├── tasks.md
            ├── analysis.md      # written by /maxi:analyze (read-only audit)
            ├── research.md
            ├── data-model.md
            └── contracts/
```

## Planning & ADR Contracts

Every newly written `plan.md` carries exactly one `Global Constraints` section containing only applicable durable cross-task constraints from the spec and constitution; transient execution state and individual mutation authority are excluded, while a durable rule requiring fresh authorization is allowed.

Every new or structurally corrected `plan.md` also carries exactly one `Review Focus` section: zero to five justified cases after scanning the spec and task tests, each naming its owning task and test; an empty scan is stated explicitly. Task interfaces, assertions and verification commands stay in their owning task bodies through projection and brief extraction. Requested design destinations and owner-only returns still govern the upstream planning handoff.

The plan owner loads the complete registered installed writing-plans skill before drafting or structural correction; an unavailable skill stops planning.

Every new ADR records its creating spec through a direct `spec` link as `spec: <full-spec-slug>`, or `spec: null` when standalone, and its `design_cycle`. An agent detecting a change to an accepted ADR whose `spec` equals the current active spec slug and has a matching `design_cycle` invokes internal `x-adr` for an agent-proposed active-spec amendment, including after a rollback from `done`: it shows the full amended ADR and exact diff, then writes only after explicit approval. Unlinked, closed-spec, or different-cycle ADRs use closed-spec supersession instead. A supersession replaces the old slug with its accepted successor in the active spec's `related_adrs`, which indexes only current accepted ADRs for review and analysis.

## Design Review & Readiness Contracts

The design review uses `skills/review/design-reviewer.md` and supplies the complete current `spec.md`, `plan.md`, and accepted ADRs named by `spec.md`'s `related_adrs`. It records SHA-256 values for the spec/plan pair and reserves an unstamped pending report before dispatch; stamped publication requires one exact terminal verdict. Task `Files` lists identify expected primary edits, not implementation allowlists. Mechanical callers, module declarations, registrations, fixtures, manifests, generated metadata, and lockfiles are nonblocking when they only implement the reviewed owning task without changing requirements, behavior beyond that task, feasibility, architecture, public contracts, task decomposition, dependency order, safety, or verification. A missing or stale approval stops `/maxi:tasks` before any write. Non-draft specification creation binds brainstorming and its unchanged builder prompt to the loaded owner snapshot. Every brainstorming exit returns through the canonical author. One fresh independent read-only builder check reads the authored spec before clarification, asks only material planning questions, and routes corrections through that same author without resetting identity. Draft-only creation and existing-spec revision keep their boundaries. The builder grants no approval, design-review count or successor authorization. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Artifact owners are skill responsibilities executed sequentially in the current agent through their required instructions; skill delegation does not inherently require another agent. The independent design reviewer remains separate. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement.

A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

Design approval uses `maxi-design-review-v1` with exact spec/plan hashes and the same decision-input digest: exact constitution bytes and names/bytes of every direct ADR Markdown file except generated README.md, regardless of status. Owners capture original hashes before reading, review the complete decision-input snapshot, and compare before report/status writes. Candidate-based stamping atomically publishes only after comparing the original supplied digest; failure preserves prior evidence. Tasks and implement resolve verifiers from loaded installed skills, never client fallbacks; legacy evidence requires a new actual review or analysis. Only `DESIGN_REVIEW_VERIFIED` permits extraction, and only `READINESS_VERIFIED` permits new/resumed implementation.

## SDD Execution & Final Review Contracts

`/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.

Upstream SDD owns the only whole-branch review. Before final-review work, internal `x-develop` persists the immutable initial task-selection anchor in the ordinary SDD ledger. On Codex it allocates a fresh reviewer for an identity handshake, persists the harness-returned canonical task path, then sends the review through a follow-up to that reviewer. Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper. It preserves every complete native review output verbatim, including all verdict lines. It also owns immutable task projection, ledger reconciliation, byte-exact Git review packages from nonempty ancestral commit ranges, and the hash-bound terminal receipt. An empty v2 successor after completed v1 migration still needs a fresh review from the recorded original implementation base. It returns `READY_TO_FINISH` only when all evidence validates. `implement` owns the sole `implementing → done` transition and never dispatches a duplicate final review.

Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors. New projections retain the preamble and render each selected TNNN heading, canonical checkbox line, and complete mapped plan-task body in tasks-file order. Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping, bijective with the positive executable plan headings; missing, duplicate, non-positive, unknown, or unmapped entries require owner correction before publication. Plans must end with LF so extraction preserves the final payload line. Closed three-character backtick or tilde fences, optionally indented, normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes. Longer or unclosed delimiters and payload lines that would toggle upstream fence state reject; fenced Task-like headings never enter native selection or completion maps. A validated active v1 projection upgrades only through an ordinary projection call to a new `<slug>-v2-p-<plan12>-t-<tasks12>-sdd.md` successor; its file and ledger remain unchanged. `--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades. Only an unchanged-source v1 upgrade completed by validated ledgers may create an empty successor, which still requires a fresh final review; structural changes that leave no work to reexecute reject.

Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed. Both commit IDs must resolve unambiguously to commits, with base an ancestor of end and end an ancestor of current HEAD; unavailable or detached completion history fails before projection reuse, reconciliation, or terminal success. The accepted annotations are `review clean` or a positive `K parked`, with exactly two seven-hex commit IDs.

A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.

Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line. A changed plan conservatively reexecutes completed tasks; a changed task line reexecutes that task. Older completions cannot override a newer pending selection. Reconciliation clears stale checked boxes for selected incomplete tasks before every dispatch. Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage. Before projection reuse or publication, any upstream `plan-path` marker must contain the physical repository-relative projection path followed by one LF. An absent marker is allowed only for a fresh empty workspace or independently anchored legacy lineage. This shared gate also precedes reconciliation and both terminal consumers; `--verify-only` never writes the marker.

Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.

Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.

The existing final reviewer receives the complete canonical spec and plan, including `Review Focus`. The complete `Declined to judge` output stays in `maxi-final-review.md`; controller dispositions use ordinary `Ruling:` ledger lines, hash-bound by the terminal receipt and returned with lineage.

## Vendored Superpowers Skills

maxi bundles superpowers skills. They're available as `maxi:<skill>` (e.g., `/maxi:brainstorming`,
`/maxi:writing-plans`, `/maxi:test-driven-development`). You do not need a separate superpowers
installation.

## Migration Entry Points

Brownfield ingress checks committed source before discovery and publication; `source_sha` must resolve to the current commit. Only its named Maxi artifacts may have local changes.

- **Migrating from github-spec-kit?** Run `/maxi:migrate-from-speckit` first — it copies your
  existing specs and constitution into the maxi layout, non-destructively.
- **Adopting maxi on an existing codebase with no specs?** Run `/maxi:migrate-from-brownfield` to
  reverse-engineer your code into `spec.md` baselines (at `status: done`, marked
  `origin: reverse-engineered`) so future changes flow through the pipeline.
- **Bootstrapping your ADR log?** Run `/maxi:migrate-adr` to import existing ADRs from other
  formats and/or discover undocumented architectural decisions from your codebase.
