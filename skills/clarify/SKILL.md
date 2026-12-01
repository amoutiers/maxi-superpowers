---
name: clarify
description: Use when the user invokes /maxi:clarify or when a spec.md has open questions, [NEEDS CLARIFICATION] markers, or ambiguous FRs — status must be "specified"
---

# clarify

Resolve open questions in an existing spec without rewriting it. Appends a `## Clarifications` section and updates FRs in place.

## Prereqs

- `docs/maxi/constitution.md` must exist — if missing, stop: *"No constitution found. Run `/maxi:constitution` first."*
- Use the coordinator's explicit canonical target when supplied; otherwise locate the in-flight spec in `docs/maxi/specs/`. Require `status: specified`.
  - If multiple specs at `status: specified`: ask user which one to clarify.
  - If none at `status: specified`: stop with *"No spec at status `specified` found. Run `/maxi:specify` to create one, or check that the target spec is in the right phase."*
  - If spec is `drafting`: stop with *"Spec is still `drafting` — run `/maxi:specify` to complete it first."*
  - If spec is `parked`: stop with *"Spec is `parked`. Run `/maxi:resume` first."*
  - If spec is `cancelled`: stop with *"Spec is `cancelled` (terminal) and cannot be clarified."*
  - If spec is `clarified` or later: stop with *"Spec is already `clarified`. No further clarification needed; proceed to `/maxi:plan`."*

## Process

1. **Read spec.md** — scan for: `[NEEDS CLARIFICATION: ...]` markers, questions in FR descriptions, vague adjectives ("fast", "robust", "user-friendly", "simple"), and missing acceptance criteria
2. **Build question list** — collect all ambiguities found; prioritize by impact (blocking FRs first)
3. **Ask up to three independent questions together** — reuse settled answers first. Group independent choices with concise recommendations; sequence only dependent questions. Ask zero questions when the actual scan is clean.
4. **Record each answer** — after each answer, note how it resolves the ambiguity
5. **Update spec.md** — three updates in the same write operation:
   a. In-place: replace `[NEEDS CLARIFICATION: ...]` markers with the resolved text in the relevant FRs
   b. Append: add/update `## Clarifications` section at the end of spec.md with Q&A pairs
   c. Frontmatter: set `updated: [today's ISO date]` (`YYYY-MM-DD`)
6. **Transition** — change `status: specified` → `status: clarified`.
7. **Return** — in owner-only context return the canonical path and `clarified` to the coordinator. Direct invocation reports phase completion and stops. Never invoke a successor yourself.

## Clarifications Section Format

```markdown
## Clarifications

**Q: [question asked]**
A: [user's answer — verbatim or paraphrased accurately]

**Q: [next question]**
A: [answer]
```

## Artifact reference links

When this skill emits prose that references another maxi artifact (an ADR, spec, plan, tasks, constitution, or repo file) — in an artifact body or in a chat report — render it as a **relative Markdown link**, not a bare slug/number/code span:
- **Visible text** = the target filename without `.md` (an ADR slug like `0003-constitution-decoupled-from-claudemd`; for generic spec artifacts use `<feature-dir>/<name>`, e.g. `0002-migrate-adr-review-fixes/spec`; non-`.md` files keep their full name).
- **URL** = a relative path from the referencing file's directory (workspace-root-relative for chat reports).
- **Do NOT** link frontmatter data values (`related_adrs` entries stay bare slugs) or within-document IDs (`FR-012`, section names).
- Applies **forward-only** — do not retro-edit existing artifacts.

## Critical Rules

- **Read before asking.** Identify ALL ambiguities first; then ask questions in priority order.
- **Grouped questions.** Ask up to three independent questions per turn; dependent questions wait for their prerequisites. Reuse settled answers and ask zero redundant questions.
- **Narrow scope.** Only resolve existing open questions. Do NOT add new requirements, expand scope, or introduce new user stories. If the user's answer suggests a scope change, note it as a potential follow-up spec.
- **No rewriting.** Do not rewrite sections for polish, style, or clarity. Only touch text that directly resolves an open question.
- **Update spec in place.** Remove `[NEEDS CLARIFICATION: ...]` markers when resolved. Don't leave them as-is.
- **Status: clarified only when complete.** Transition status only after all identified open questions are resolved or explicitly deferred.
- **Owner-only writes.** This skill writes only `spec.md`; it never writes review records or successor artifacts.
- **User says "no open questions"?** You still MUST scan spec.md yourself before accepting this. If you find ambiguities after scanning, ask about them. If the spec is genuinely clean after your own review, you may set status: clarified and report this to the user.

## Red Flags

- No questions asked; skill just rewrites sections → narrow scope, resolve open Qs only
- Asking more than three independent questions in one message → group at most three
- `[NEEDS CLARIFICATION: ...]` markers still in spec.md after clarification → must update in place
- Running on a spec with `status: planned` or later → wrong phase, stop immediately
- Adding new FR-### items not in the original spec → scope creep, defer to new `/maxi:specify`
- "Cleaning up" or "polishing" prose that isn't tied to an open question → out of scope
- User suggests a new feature mid-Q&A → note it as a follow-up spec, do NOT add to current spec
- Skipping self-scan because user says spec is fine → always scan yourself first
