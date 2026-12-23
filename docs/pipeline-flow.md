# Pipeline Flow

Visual map of the maxi command pipeline: phase sequence, status transitions, re-run loops, and delegations to vendored superpowers skills.

For the authoritative source on delegation and gating rules, see [delegation-map.md](delegation-map.md).

```mermaid
flowchart TD
    subgraph row1[" "]
        direction LR

        subgraph lifecycle["Lifecycle Skills (maxi-native)"]
            PARK["/maxi:park\n─────────────\nany active → parked\n(stores parked_from:)"]
            RESUME["/maxi:resume\n─────────────\nparked → parked_from\n(clears parked_from:)"]
            CANCEL["/maxi:cancel\n─────────────\nany active → cancelled\n(terminal)"]
            REVISE["/maxi:revise\n─────────────\nrollback to earlier phase\n(authorized design revision)"]
            BOARD["/maxi:board\n─────────────\nread-only kanban\n(no state change)"]
            PARKED(["⏸ parked\n(non-terminal)"])
            CANCELLED(["✗ cancelled\n(terminal)"])
        end

        subgraph pipeline["Main Pipeline (maxi-native)"]
            CONSTITUTION["/maxi:constitution\n─────────────\nwrites docs/maxi/constitution.md"]
            SPECIFY["/maxi:specify\n─────────────\nowner: drafting → specified\ncoordinator: clarified or planned"]
            CLARIFY["/maxi:clarify\n─────────────\nspecified → clarified\n(zero to three questions)"]
            PLAN["/maxi:plan\n─────────────\nclarified → planned\none Review Focus"]
            DESIGN_REVIEW{{"design review\ndedicated artifact brief;\nreport owner; bounded round"}}
            TASKS["/maxi:tasks\n─────────────\nplanned → tasked\n(extraction only)"]
            ANALYZE["/maxi:analyze\n─────────────\ntasked → analyzed\n(stamped 7-pass audit)"]
            IMPLEMENT["/maxi:implement\n─────────────\nanalyzed → implementing → done"]
            DEVELOP["/maxi:x-develop\n─────────────\ncontent + Git resume checks\n+ upstream SDD + terminal receipt"]
            READY{{"READY_TO_FINISH\nvalidated receipt gate"}}
            GIT_OUTCOME["Git outcome\nintegrated / awaiting decision /\ndeliberately retained / blocked"]
            ADR["x-adr\n─────────────\n(internal ADR\ncreate/amend)"]
            REVIEW["/maxi:review\n─────────────\n(direct report-only;\nno status change)"]
            DONE(["✓ done"])
        end
    end

    subgraph vendored["Superpowers (vendored)"]
        BRAINSTORMING["/maxi:brainstorming\nowner-bound intake"]
        BUILDER["Bundled builder check\none read-only check after author\nbefore clarification; no approval"]
        WRITING_PLANS["/maxi:writing-plans"]
        CODE_REVIEW["/maxi:requesting-code-review"]
        BRANCH_FINISH["/maxi:finishing-a-development-branch"]
    end

    %% Main pipeline transitions (thick arrows)
    CONSTITUTION ==> SPECIFY
    SPECIFY ==>|"specified → clarified"| CLARIFY
    CLARIFY ==>|"design destination only: clarified → planned"| PLAN
    PLAN ==>|"coordinator round or standalone initial review"| DESIGN_REVIEW
    DESIGN_REVIEW ==>|"separate tasks request; current approval"| TASKS
    DESIGN_REVIEW -->|"coordinated first rejection: owners correct once"| PLAN
    TASKS ==>|"tasked → analyzed"| ANALYZE
    ANALYZE ==>|"maxi-readiness-v2 verified"| IMPLEMENT
    IMPLEMENT ==>|"delegates execution"| DEVELOP
    DEVELOP ==>|"hash-bound terminal evidence"| READY
    READY ==>|"implement persists done"| DONE
    DONE -.->|"after done only"| BRANCH_FINISH
    BRANCH_FINISH -.->|"report exact scope and evidence"| GIT_OUTCOME

    %% Analyze re-run loop
    ANALYZE -->|"Pass G CRITICAL →\nre-run after fix"| ANALYZE

    %% Lifecycle transitions (thin arrows)
    PARK -->|"any active status"| PARKED
    PARKED -->|"restores parked_from status"| RESUME
    RESUME -->|"back into pipeline\nat prior status"| CLARIFY
    CANCEL -->|"any active status"| CANCELLED
    REVISE -->|"rollback: clarified/planned/\ntasked/analyzed; specified\nfor source-spec gaps; done\nincrements design_cycle"| CLARIFY

    %% Invisible links to anchor vendored below both blocks
    DONE ~~~ BRAINSTORMING
    DONE ~~~ WRITING_PLANS
    CANCELLED ~~~ CODE_REVIEW

    %% Delegations to superpowers (dashed arrows)
    SPECIFY -.->|"delegates; every exit returns to author"| BRAINSTORMING
    SPECIFY -.->|"non-draft creation only"| BUILDER
    PLAN -.->|"delegates"| WRITING_PLANS
    PLAN -.->|"arch choice detected"| ADR
    IMPLEMENT -.->|"unplanned fork"| ADR
    DEVELOP -.->|"SDD final review with spec and plan"| CODE_REVIEW
    REVIEW -->|"explicit fresh artifact review"| DESIGN_REVIEW
    PLAN -->|"explicit correction\nreturns to planned"| PLAN
    TASKS -->|"explicit correction\nreturns to tasked"| TASKS
```

## Legend

| Arrow style | Meaning |
|---|---|
| `==>` thick arrow | Available forward route; requested destination limits automatic handoffs and preserves plan-only returns |
| `-->` thin arrow | Re-run loop or lifecycle state transition |
| `-.->` dashed arrow | Delegation to a vendored superpowers skill or internal skill |
| `{...}` gate | Required external review handoff; no status transition |

## Notes

- Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added.

- Maxi operations bind delegated skills and helpers to the loaded owner's physical installed snapshot through [resolve-skill.sh](../skills/using-maxi/resolve-skill.sh); missing bundled instructions stop the handoff. Codex SDD loads [codex-waiting.md](../skills/x-develop/codex-waiting.md): event waits respect platform and communication limits, while silent-child reconciliation uses five-minute elapsed intervals. An unchanged timeout continues the wait without fresh inspection. These runtime adaptations preserve the existing phase and review gates. Helper lookup skips sibling instructions. `implement`, `x-develop` and SDD share one controller that directly dispatches workers and independent reviewers.
- The imported superpowers v7.1.0 inventory has 15 upstream skills alongside 19 Maxi-native skills. Its Native mode does not provide a Maxi implementation receipt; `/maxi:implement` still delegates execution to upstream SDD.
- `/maxi:constitution` has no status prerequisite — it can run at any time.
- Every forward phase is mandatory and must run in order — no phase may be skipped.
- The loaded `using-maxi` skill triggers Git closure for completed local batches and independent external waits. The current chat or explicitly named coordinator owns one decision. After `done`, `implement` delegates to the existing Superpowers finishing skill and reports the Git outcome, exact branch/worktree and batch, evidence, and next action. Outside Maxi, maintenance needs its own explicit bounded authorization and checks. Outcomes are reporting dispositions, not FSM statuses; a partial Maxi spec remains incomplete.
- `/maxi:analyze` is non-destructive and can be re-run at any status from `tasked` onward; status does not change after the first run.
- A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

Design approval uses `maxi-design-review-v1` with exact spec/plan hashes and the same decision-input digest: exact constitution bytes and names/bytes of every direct ADR Markdown file except generated README.md, regardless of status. Owners capture original hashes before reading, review the complete decision-input snapshot, and compare before report/status writes. Candidate-based stamping atomically publishes only after comparing the original supplied digest; failure preserves prior evidence. Tasks and implement resolve verifiers from loaded installed skills, never client fallbacks; legacy evidence requires a new actual review or analysis. Only `DESIGN_REVIEW_VERIFIED` permits extraction, and only `READINESS_VERIFIED` permits new/resumed implementation.
- `x-adr` is internal and is never invoked directly by the user. Every new ADR records its creating spec through a direct `spec` link or uses `spec: null`, plus its `design_cycle`. A detected change to an accepted ADR linked to the current active spec with a matching `design_cycle` triggers an agent-proposed active-spec amendment, including after a rollback from `done`: `x-adr` shows the full amended ADR and exact diff, then writes only after explicit approval. A `done` rollback increments the cycle, so missing, null, different-cycle, or specs at `done`, `parked`, or `cancelled`, use closed-spec supersession instead. Supersession replaces the old slug in the active spec's `related_adrs` with the accepted successor, keeping review inputs current. This cross-cutting route does not add a status or transition.
- Non-draft specification creation binds brainstorming and its unchanged builder prompt to the loaded owner snapshot. Every brainstorming exit returns through the canonical author. One fresh independent read-only builder check reads the authored spec before clarification, asks only material planning questions, and routes corrections through that same author without resetting identity. Draft-only creation and existing-spec revision keep their boundaries. The builder grants no approval, design-review count or successor authorization. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Artifact owners are skill responsibilities executed sequentially in the current agent through their required instructions; skill delegation does not inherently require another agent. The independent design reviewer remains separate. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement. The dedicated reviewer receives the complete current artifacts and accepted `related_adrs`; missing or stale approval blocks task extraction. Task `Files` lists identify primary edits, not implementation allowlists.
- Every newly written `plan.md` carries exactly one `Global Constraints` section containing only applicable durable cross-task constraints from the spec and constitution; transient execution state and individual mutation authority are excluded, while a durable rule requiring fresh authorization is allowed.

- Every new or structurally corrected `plan.md` also carries exactly one `Review Focus` section: zero to five justified cases after scanning the spec and task tests, each naming its owning task and test; an empty scan is stated explicitly. Task interfaces, assertions and verification commands stay in their owning task bodies through projection and brief extraction. Requested design destinations and owner-only returns still govern the upstream planning handoff.

- The plan owner loads the complete registered installed writing-plans skill before drafting or structural correction; an unavailable skill stops planning.
- The 19 Maxi-native skills: 13 user-facing, 2 internal, 1 session, and 3 migration skills. The 10-state FSM remains unchanged. `/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.
- Upstream SDD owns the only whole-branch review. Before final-review work, `/maxi:x-develop` persists the immutable initial task-selection anchor in the ordinary SDD ledger. On Codex it allocates a fresh reviewer for an identity handshake, persists the harness-returned canonical task path, then sends the review through a follow-up to that reviewer. Before substantive review dispatch, `x-develop` resolves both endpoints to full commit IDs and generates and byte-compares the canonical package through the bound upstream helper. It preserves every complete native review output verbatim, including all verdict lines. It regenerates each Git review package byte-for-byte from a nonempty ancestral commit range and returns `READY_TO_FINISH` only with a valid hash-bound terminal receipt. A completed v1 migration with no selected v2 tasks still needs a fresh review from the recorded original implementation base. `/maxi:implement` alone then persists `done`; it never dispatches a duplicate final review.
- Current execution uses complete-body `maxi-v2` projections; immutable `maxi-v1` files remain verifiable historical predecessors. New projections retain the preamble and render each selected TNNN heading, canonical checkbox line, and complete mapped plan-task body in tasks-file order. Every canonical task, including checked tasks, requires exactly one terminal `(plan Task N)` mapping, bijective with the positive executable plan headings; missing, duplicate, non-positive, unknown, or unmapped entries require owner correction before publication. Plans must end with LF so extraction preserves the final payload line. Closed three-character backtick or tilde fences, optionally indented, normalize to column-zero triple backticks in the preamble and task bodies while preserving payload bytes. Longer or unclosed delimiters and payload lines that would toggle upstream fence state reject; fenced Task-like headings never enter native selection or completion maps. A validated active v1 projection upgrades only through an ordinary projection call to a new `<slug>-v2-p-<plan12>-t-<tasks12>-sdd.md` successor; its file and ledger remain unchanged. `--verify-only` requires an existing current v2 identity and never creates project directories, evidence, or upgrades. Only an unchanged-source v1 upgrade completed by validated ledgers may create an empty successor, which still requires a fresh final review; structural changes that leave no work to reexecute reject.

- Only canonical annotated upstream completion records acquit tasks; bare or malformed completion lines fail closed. Both commit IDs must resolve unambiguously to commits, with base an ancestor of end and end an ancestor of current HEAD; unavailable or detached completion history fails before projection reuse, reconciliation, or terminal success. The accepted annotations are `review clean` or a positive `K parked`, with exactly two seven-hex commit IDs.
- A null fix package requires exactly `**Ready to merge?** Yes`; a non-null byte-exact fix package requires the initial `**Ready to merge?** With fixes` or `**Ready to merge?** No` plus exactly `**Fix round:** All findings addressed, no new Critical/Important breakage`.
- Completion reuse requires the latest selection of that TNNN to be complete, with an unchanged exact plan hash and canonical task line. A changed plan conservatively reexecutes completed tasks; a changed task line reexecutes that task. Older completions cannot override a newer pending selection. Reconciliation clears stale checked boxes for selected incomplete tasks before every dispatch. Every projection's exact distributed bytes are SHA-256-bound by its ordinary SDD ledger; missing, duplicate, malformed, or mismatched projection-byte anchors fail closed across the current and predecessor lineage. Before projection reuse or publication, any upstream `plan-path` marker must contain the physical repository-relative projection path followed by one LF. An absent marker is allowed only for a fresh empty workspace or independently anchored legacy lineage. This shared gate also precedes reconciliation and both terminal consumers; `--verify-only` never writes the marker.
- Removing an anchored incomplete `TNNN` during structural correction fails before successor creation and leaves the active-projection pointer unchanged.
- Complete ledger lines containing `Ruling:` are preserved byte-for-byte in lineage order and hash-bound by the terminal receipt.
- The existing final reviewer receives the complete canonical spec and plan, including `Review Focus`. The complete `Declined to judge` output stays in `maxi-final-review.md`; controller dispositions use ordinary `Ruling:` ledger lines, hash-bound by the terminal receipt and returned with lineage.
- The three fixed boundaries are design review after the normal plan write, readiness review in `/maxi:analyze` before implementation, and the upstream SDD final implementation review. They are gates, not statuses or automatic phase transitions.
- **Lifecycle skills** (`park`, `resume`, `cancel`, `revise`) operate on any in-flight spec — they are orthogonal to the main forward pipeline.
- `/maxi:revise` is the only skill that makes `status:` go backwards. `RESUME` restores to the exact prior status stored in `parked_from:` — the `CLARIFY` node in the diagram is illustrative.
- `/maxi:revise` offers the exceptional `specified` rollback only for a demonstrated missing or ambiguous requirement in the source spec; it resumes at `clarify` and never reruns `specify`.
- `/maxi:board` is read-only — it never changes status.
- **Ingress skills** (`migrate-from-speckit`, `migrate-from-brownfield`) document already-implemented code, so they create specs at a terminal/advanced status on creation rather than walking the forward pipeline. They mark provenance (`origin:` / inferred status) and never alter forward-spec gating — sanctioned by the constitution's migration-ingress clause and [ADR-0011](maxi/adr/0011-migration-ingress-terminal-status.md). No new FSM status is introduced.

Brownfield ingress checks committed source before discovery and publication; `source_sha` must resolve to the current commit. Only its named Maxi artifacts may have local changes.

## FSM Status Set

The 10-state FSM remains unchanged. Plan content sections and review boundaries do not add states or transitions.

```
drafting → specified → clarified → planned → tasked → analyzed → implementing → done
                                                                         ↕             ↕
                                                                      parked      cancelled
```

`parked` is reachable from any active status (via `/maxi:park`) and restores to its prior status (via `/maxi:resume`). `cancelled` is terminal.


### Full review delivery in 2.11

Retain full owner coverage. Send one indexed snapshot per reserved pass, inline unless ordered native reads are available before publication. Before stamping, verify the dispatch and verdict directly in the native controller and reviewer journals for that pass. The current adapter supports Codex. Missing proof preserves the reservation, including on resume. Apply the installed SDD branch guard before implementation writes. Verify the Maxi projection before every brief, including cached resumes.
