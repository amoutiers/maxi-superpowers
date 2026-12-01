---
name: migrate-from-speckit
description: Use when the user invokes /maxi:migrate-from-speckit or asks to migrate a github-spec-kit project to maxi conventions — detects .specify/ directory, previews the migration plan, confirms with user, then runs migrate.sh
user-invocable: true
---

# migrate-from-speckit

One-shot migration from [github-spec-kit](https://github.com/github/spec-kit) to maxi conventions. Copies specs to `docs/maxi/specs/`, copies the constitution to `docs/maxi/constitution.md`, adds YAML frontmatter, and infers maxi status from files present.

**Non-destructive:** originals in `specs/` and `.specify/` are never touched.

## The Iron Rule: Always Use migrate.sh

**You MUST run `migrate.sh` for ALL file operations.** Do NOT implement the migration logic yourself with bash loops, Edit tool calls, or Read/Write sequences.

Rationalizations that are NEVER valid:
- "I'll do it with bash — more transparent" → `migrate.sh` handles everything
- "I only need to add frontmatter to a few files" → still use `migrate.sh`
- "The script feels like a black box" → the script IS the implementation; the skill IS the workflow

## Prerequisites

Before anything else, verify you are in a spec-kit project:

1. `.specify/` directory exists at CWD
2. At least one `specs/NNN-*` directory exists

If either is missing: stop immediately.
> *"Not a spec-kit project: `.specify/` or `specs/NNN-*` not found. Nothing to migrate."*

## Workflow

```dot
digraph migrate {
    "Detect spec-kit" [shape=diamond];
    "STOP: not a spec-kit project" [shape=box];
    "Check clobber guard" [shape=diamond];
    "STOP: docs/maxi/specs/ already non-empty" [shape=box];
    "Run migrate.sh --preview" [shape=box];
    "Wait for explicit user confirmation" [shape=diamond];
    "User cancelled" [shape=box];
    "Run migrate.sh --apply" [shape=box];
    "Report summary + next steps" [shape=box];

    "Detect spec-kit" -> "STOP: not a spec-kit project" [label="missing"];
    "Detect spec-kit" -> "Check clobber guard" [label="present"];
    "Check clobber guard" -> "STOP: docs/maxi/specs/ already non-empty" [label="non-empty"];
    "Check clobber guard" -> "Run migrate.sh --preview" [label="empty or absent"];
    "Run migrate.sh --preview" -> "Wait for explicit user confirmation";
    "Wait for explicit user confirmation" -> "User cancelled" [label="no"];
    "Wait for explicit user confirmation" -> "Run migrate.sh --apply" [label="yes"];
    "Run migrate.sh --apply" -> "Report summary + next steps";
}
```

## Step-by-Step

**Step 1 — Detection**

```bash
[[ -d .specify ]] || die
compgen -G "specs/[0-9][0-9][0-9]-*" >/dev/null || die
```

Stop with the message above if either check fails.

**Step 2 — Clobber guard**

```bash
if [[ -d docs/maxi/specs ]] && [[ -n "$(ls -A docs/maxi/specs 2>/dev/null)" ]]; then
  echo "docs/maxi/specs/ already exists and is non-empty. Aborting."
  exit 1
fi
```

Do not proceed past this point without a clean target.

**Step 3 — Resolve helper & Preview**

Take the exact loaded `migrate-from-speckit/SKILL.md` path from the skill loader, canonicalize its directory with `cd -P`, and resolve the adjacent `migrate.sh` as `migrate_script` (requiring a readable regular, non-symlink file; never rely on a client-relative `skills/...` path):

```bash
migrate_script="$(cd -P "$(dirname "$loaded_skill")" && pwd)/migrate.sh"
test -f "$migrate_script" && test ! -L "$migrate_script"
bash "$migrate_script" --preview
```

The script prints a manifest: constitution path, every spec's source → target, its inferred status (and the reason), and which aux files are present.

**Step 4 — Confirm**

Show the preview output to the user. Ask: *"Proceed with migration? (y/N)"*

Wait for explicit `y` or `yes`. Any other response → abort.

**Step 5 — Apply**

```bash
bash "$migrate_script" --apply
```

The script does the work. Report its output to the user verbatim.

**Step 6 — Report next steps**

After `--apply` exits 0, tell the user:

> "Migration complete. Originals in `specs/` and `.specify/` are untouched. Review `docs/maxi/specs/`. Next: run `/maxi:migrate-adr` to bootstrap your ADR log — it imports any existing ADRs and discovers undocumented architectural decisions from your code (spec-kit migration does not bring ADRs over). Then `/maxi:specify` to add new features."

If any migrated spec landed at status `planned`, `tasked`, or `done`, it will have a `## Migration Notes` section at the bottom of its `spec.md` documenting which maxi pipeline phases were not run (trusted from spec-kit history). Mention this to the user so they are aware.

## What migrate.sh does (reference)

The script handles these transforms — you do NOT need to re-implement any of this:

| What | How |
|------|-----|
| Constitution | Copies `.specify/memory/constitution.md` → `docs/maxi/constitution.md` (skips if target exists) |
| Spec dirs | `cp -r specs/NNN-slug/ docs/maxi/specs/NNN-slug/` |
| spec.md frontmatter | Prepends YAML `slug/created/updated/status`; strips inline `**Status**:`, `**Created**:`, `**Feature Branch**:`, `**Input**:` lines |
| Status inference | Shipped OR retrospective.md → `done`; tasks.md → `tasked`; plan.md → `planned`; else → `specified` |
| plan.md / tasks.md | Prepends YAML frontmatter if absent |
| Missing spec.md | Warns and skips the folder; does not abort |
| Aux files | `contracts/`, `data-model.md`, `quickstart.md`, `research.md`, `retrospective.md` — copied verbatim |

## Artifact reference links

When this skill emits prose that references another maxi artifact (an ADR, spec, plan, tasks, constitution, or repo file) — in an artifact body or in a chat report — render it as a **relative Markdown link**, not a bare slug/number/code span:
- **Visible text** = the target filename without `.md` (an ADR slug like `0003-constitution-decoupled-from-claudemd`; for generic spec artifacts use `<feature-dir>/<name>`, e.g. `0002-migrate-adr-review-fixes/spec`; non-`.md` files keep their full name).
- **URL** = a relative path from the referencing file's directory (workspace-root-relative for chat reports).
- **Do NOT** link frontmatter data values (`related_adrs` entries stay bare slugs) or within-document IDs (`FR-012`, section names).
- Applies **forward-only** — do not retro-edit existing artifacts.

## Red Flags

- Calling `migrate.sh` once then manually editing individual files → don't; the script handles all transforms
- Asking the user "should I delete `specs/` or `.specify/`?" → originals stay; do not ask
- Proceeding without explicit confirmation after the preview → always wait for `y`
- Running `--apply` against a non-empty `docs/maxi/specs/` → the clobber guard fires; stop
- Using `git mv` instead of `cp` → originals must be preserved; use cp only
