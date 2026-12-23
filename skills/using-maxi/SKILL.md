---
name: using-maxi
description: Use when starting any conversation for a Maxi project check, completing a local maintenance batch, reporting an external operational wait, or referencing pipeline phases, commands, artifacts, or statuses
---

<SUBAGENT-STOP>
If you were dispatched as a subagent to execute a specific task, ignore this skill.
</SUBAGENT-STOP>

# maxi — Spec-Driven Development Pipeline

maxi adds a strict spec-driven pipeline to superpowers. The 19 Maxi-native skills: 13 user-facing, 2 internal, 1 session, and 3 migration skills.
Superpowers v7.1.0 contributes 15 vendored skills. Its imported Native mode does not replace Maxi's SDD execution and completion contract.

## Conversation-start project check

At conversation start, check whether `docs/maxi/` exists in the current project. If `docs/maxi/` does not exist, stop automatic bootstrap here and leave the pipeline inactive. An explicit Maxi command still runs its own prerequisites, including constitution creation for a new project. If `docs/maxi/` exists, activate the session instructions below.

Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added.

## Runtime binding

For a Maxi operation, load [skill-resolution.md](skill-resolution.md) and bind delegated skills and their helpers to the loaded Maxi owner's physical installed snapshot with `resolve-skill.sh`. Missing bundled instructions stop that handoff. On Codex, `x-develop` loads [codex-waiting.md](../x-develop/codex-waiting.md): event waits respect platform and communication limits; unchanged timeouts continue the wait, with silent-child reconciliation at five-minute elapsed intervals. Helper lookup skips sibling instructions. `implement`, `x-develop` and SDD share one controller that directly dispatches workers and independent reviewers.

## The Pipeline

```
/maxi:constitution  → establish project principles
/maxi:specify       → author + one builder check + clarify (clarified); design validation adds plan + bounded review
/maxi:clarify       → direct owner for a specified spec (clarified)
/maxi:plan          → owner writes plan.md with Review Focus (planned); standalone initial planning reviews once; coordinator owns its round
/maxi:tasks         → extract tasks.md after a current design review (tasked)
/maxi:analyze       → stamped readiness review before implementation (analyzed)
/maxi:implement     → require current readiness contract; delegate to x-develop
```

## Status State Machine

```
drafting → specified → clarified → planned → tasked → analyzed → implementing → done
                                  ↕ parked (resumable from any active status)
                                  ✗ cancelled (terminal)
```

The 10-state FSM remains unchanged. The three fixed review boundaries are design review after the normal plan write, readiness review in `/maxi:analyze` before implementation, and the upstream SDD final implementation review. They are gates, not statuses or automatic phase transitions.

## Phase Gating

| Skill | Required status | Produces |
|---|---|---|
| `/maxi:constitution` | — | `docs/maxi/constitution.md` |
| `/maxi:specify` | constitution exists | owner `specified`; destination `clarified`, or `planned` plus verdict for design validation |
| `/maxi:clarify` | `specified` | `clarified`; zero questions when clean, up to three independent questions |
| `/maxi:plan` | `clarified`; documented correction mode | owner `planned`; one initial review when standalone, coordinator owns bounded round |
| `/maxi:revise` | `clarified` or later including `done`, excluding parked/cancelled | rollback/note then affected owners to requested design destination |
| `/maxi:review` | current `spec.md` and `plan.md`; direct review request or coordinated pass | `reviews/design-review.md` |
| `/maxi:tasks` | `planned` plus current approved `reviews/design-review.md` | `tasked` |
| `/maxi:analyze` | `tasked`+ | `analyzed` plus stamped `maxi-readiness-v2` report |
| `/maxi:implement` | `analyzed` or `implementing`; current `maxi-readiness-v2` contract | `done` after `READY_TO_FINISH` |

## Git Closure

When a local batch is complete or independently awaits external acceptance, its current chat evaluates the exact branch/worktree, batch, verification, review, applicable authorization, and existing work tracking. An explicitly named integration coordinator owns the decision instead; report readiness through the authorized workflow without making a second decision or messaging another chat without authorization. An external wait does not block a separately ready local batch. An unmet requirement in the current Maxi spec does: do not relabel a partial spec as maintenance. Outside the pipeline, use only an explicitly authorized, bounded maintenance scope with its required checks and review.

After the normal Maxi gates, `implement` persists `done` before invoking `/maxi:finishing-a-development-branch` from the bound snapshot. For ready maintenance, the current owner uses that same finishing skill and native worktree tools. Apply existing authorization to the exact operation without asking again; a request for a decision alone grants no merge, push, or publication authority. Keep local integration separate from push and publication. Preserve concurrent work, in-use worktrees, and useful ignored evidence. Retain an explicit keep decision and its resume condition in existing tracking; an unchanged deferral needs no second decision. Report one Git disposition, exact scope, evidence, and next action, including both actual main and batch commit IDs when combined verification fails. These dispositions are reports, not pipeline statuses.

## Key Rules

- Never skip the constitution step.
- Never hand-edit `status:` frontmatter.
- ADRs are append-only after their creating spec closes. An agent-proposed, explicitly approved `x-adr` amendment is permitted while its linked spec is active with a matching `design_cycle`, including after a rollback from `done`.
- Load [reference.md](reference.md) on demand for the complete design-review, readiness, ADR, brownfield, and SDD projection/final-review contracts.


### Full review delivery in 2.11

Retain full owner coverage. Send one indexed snapshot per reserved pass, inline unless ordered native reads are available before publication. Before stamping, verify the dispatch and verdict directly in the native controller and reviewer journals for that pass. The current adapter supports Codex. Missing proof preserves the reservation, including on resume. Apply the installed SDD branch guard before implementation writes. Verify the Maxi projection before every brief, including cached resumes.
