# maxi-superpowers

![maxi-superpowers](assets/logo.svg)

A spec-driven development plugin for Claude Code, Antigravity, Codex App, Codex CLI, Cursor, Devin CLI, Factory Droid, Gemini CLI, GitHub Copilot CLI, Grok Build CLI, Kimi Code, Muse, OpenCode, Pi, Qwen Code, and Hermes Agent. Its 19 maxi-native skills turn "build me X" into a disciplined pipeline: **constitution → spec → clarify → plan → tasks → analyze → implement**. Each phase requires the design artifacts for the next. Implementation delegates to [superpowers](https://github.com/obra/superpowers) (TDD, subagents, code review).

**Why maxi?**

- **Design before code** — every feature gets a written spec, plan, and task list, not just a prompt and a diff.
- **Phase gating** — skills refuse to run out of order, so you can't skip clarification and discover the gap at implementation time.
- **Decisions are recorded** — architectural choices become ADRs automatically (with your consent), so the *why* survives.
- **Greenfield or brownfield** — start a fresh project, or reverse-engineer an existing codebase into spec baselines.

## Installation

### Supported harness surfaces

| Harness | Maxi packaging or distribution path |
|---|---|
| Claude Code | `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and gated `hooks/hooks.json` → `hooks/session-start` |
| Antigravity | Native `.antigravity-plugin/plugin.json` with skill discovery and project-aware `using-maxi` bootstrap; no session-start hook |
| Codex App | `.agents/plugins/marketplace.json` → `plugins/maxi` → `.codex-plugin/plugin.json`; native skill discovery with `hooks: {}` |
| Codex CLI | Same Codex marketplace and `.codex-plugin/plugin.json` path as the app; native skill discovery, no SessionStart hook |
| Cursor | `.cursor-plugin/plugin.json` → `skills/` plus `hooks/hooks-cursor.json` → gated `hooks/session-start` |
| Devin CLI | Metadata-only `.devin-plugin/plugin.json` |
| Factory Droid | Marketplace-only distribution path; no dedicated in-repo manifest or adapter |
| Gemini CLI | `gemini-extension.json` → declarative `GEMINI.md` imports |
| GitHub Copilot CLI | Marketplace-only distribution path using the shared root `hooks/hooks.json` → gated `hooks/session-start` |
| Grok Build CLI | Marketplace-only distribution path; no dedicated in-repo manifest or adapter |
| Kimi Code | Declarative `.kimi-plugin/plugin.json` with `sessionStart.skill: using-maxi` and inline tool mapping |
| Muse | `.muse-plugin/plugin.json` with all 34 skills and a gated Bash `SessionStart` hook; native plugin loading remains unqualified |
| OpenCode | `package.json` → root `index.js` → `.opencode/plugins/maxi.js`, with V1/V2 exports and root-session `docs/maxi/` gating |
| Pi | `package.json` `pi` section → `.pi/extensions/maxi.ts`, gated at session start and after compaction |
| Qwen Code | Claude marketplace conversion from a separate marketplace root, using the gated `hooks/hooks.json` fallback |
| Hermes Agent | `.hermes-plugin/plugin.yaml` → `.hermes-plugin/__init__.py`, with a short gated first-turn bootstrap |

Gemini and Kimi are declarative surfaces. Their manifests cannot inspect the current working directory before loading `GEMINI.md` or `using-maxi`, so the bootstrap may load outside projects containing `docs/maxi/`. Executable adapters remain gated.

The [October 2026 local qualification report](docs/superpowers/qualification/2026-10-17-superpowers-7-adaptation.md) separates actual installed Codex behavior, Antigravity CLI discovery probes, deterministic adapter checks and remaining native host limits.

Hermes keeps its injected context below 10,000 characters by asking its native loader for `skill_view("maxi:using-maxi")` and including only the Hermes tool mapping. Hermes has no post-compaction hook; if a long session compacts away the first-turn bootstrap, start a fresh session.

### For Claude Code
```bash
# From the plugin marketplace (plugin name: maxi):
claude plugin install maxi

# Or install locally:
git clone https://github.com/amoutiers/maxi-superpowers
cd maxi-superpowers
claude plugin install .
```

### For Codex App and Codex CLI
```bash
# Install this repository as a Codex marketplace, then install the maxi plugin:
git clone https://github.com/amoutiers/maxi-superpowers
codex plugin marketplace add ./maxi-superpowers
codex plugin add maxi@maxi-superpowers
```

Codex App users can install the same `maxi` entry from the Plugins sidebar. Both Codex surfaces load the Maxi skills natively from `.codex-plugin/plugin.json`. Its empty `hooks: {}` object prevents SessionStart auto-discovery, so start by invoking the relevant skill directly (for example, ask Codex to use `maxi:constitution`).

### For Antigravity
```bash
# Install from this repository:
agy plugin install https://github.com/amoutiers/maxi-superpowers

# Or install locally:
git clone https://github.com/amoutiers/maxi-superpowers
cd maxi-superpowers
agy plugin install .
```

Antigravity uses `.antigravity-plugin/plugin.json` and native skill discovery without a session-start hook. The `using-maxi` description requests a conversation-start project check; its body activates the pipeline only when `docs/maxi/` exists. An explicit Maxi command retains its own prerequisites. No root rule or per-model-call hook is added. Reinstall with the same command to update. Native package validation and actual conversation behavior are separate qualification steps.

### For Cursor
Install from Cursor's plugin marketplace. `.cursor-plugin/plugin.json` points Cursor to the skills directory and `hooks/hooks-cursor.json`; the hook emits Cursor's `additional_context` shape.

### For Muse

`.muse-plugin/plugin.json` declares all 34 skills and the gated Bash session hook. Both public Muse binaries checked during this adaptation reject plugin commands with `plugins are not available in this build`, so native plugin installation, discovery and the local `./` marketplace catalog remain unqualified. The pinned catalog follows the vendored Superpowers format; the [current Muse marketplace guide](https://meta-models.github.io/muse-code-sdk/next/guides/plugins/concepts/marketplaces-and-updates/) describes a different catalog format.

The [Muse manifest reference](https://meta-models.github.io/muse-code-sdk/next/guides/plugins/reference/manifest/) disallows symlinks in a plugin package. For future validation on a plugin-enabled host, stage only the declared regular files outside this checkout:

```bash
stage=$(mktemp -d)
mkdir -p "$stage/.muse-plugin" "$stage/hooks"
cp .muse-plugin/plugin.json "$stage/.muse-plugin/"
cp -R skills "$stage/skills"
cp hooks/session-start "$stage/hooks/"
test -z "$(find "$stage" -type l -print -quit)"
```

This staging leaves the checkout's existing symlinks intact. It is a local package inventory check, not a native installation result.

### For Qwen Code

Qwen Code 0.24.6 converts the Claude marketplace surface and discovers all 34 Maxi skills when the unchanged checkout is placed under `plugins/maxi` of a separate local marketplace. Installing this multi-harness repository root directly selects its Gemini manifest in that version. A local marketplace can be assembled from a clean checkout:

```bash
marketplace=$(mktemp -d)
mkdir -p "$marketplace/.claude-plugin" "$marketplace/plugins/maxi"
git archive HEAD | tar -x -C "$marketplace/plugins/maxi"
printf '%s\n' '{"name":"maxi-local","owner":{"name":"maxi-superpowers contributors"},"plugins":[{"name":"maxi","source":"./plugins/maxi"}]}' > "$marketplace/.claude-plugin/marketplace.json"
qwen extensions install "$marketplace" --consent --scope user
```

Select `maxi` in the interactive marketplace menu, then verify the enabled extension with `qwen extensions list`. A noninteractive command returning zero at the selection menu does not prove installation. The converted extension retains `hooks/hooks.json`; Qwen loads it when its generated manifest has no inline hooks. The session hook injects Maxi context only in projects containing `docs/maxi/`.

### For OpenCode
Add the package to `opencode.json`. OpenCode V1 uses `plugin`:
```json
{
  "plugin": ["maxi-superpowers@git+https://github.com/amoutiers/maxi-superpowers.git"]
}
```
OpenCode V2 uses `plugins`:
```json
{
  "plugins": ["maxi-superpowers@git+https://github.com/amoutiers/maxi-superpowers.git"]
}
```
Then restart OpenCode. The bootstrap is gated by the session project's
`docs/maxi/` directory. See [`.opencode/INSTALL.md`](.opencode/INSTALL.md) for details.

### For Pi
Install maxi as a Pi package from this repository:
```bash
pi install git:github.com/amoutiers/maxi-superpowers
```

For local development, run Pi with this checkout loaded as a temporary package:
```bash
pi -e /path/to/maxi-superpowers
```

### For Devin CLI, Gemini CLI, Kimi Code, and Hermes Agent

These repository installs consume the dedicated surfaces listed above:

```bash
devin plugins install amoutiers/maxi-superpowers
gemini extensions install https://github.com/amoutiers/maxi-superpowers
hermes plugins install amoutiers/maxi-superpowers --enable
```

These commands use each harness's repository-install form. Local checks validate the packaging surfaces. Live remote installation remains unverified.

For Kimi Code, open `/plugins` and install from its marketplace, or install this repository with `/plugins install https://github.com/amoutiers/maxi-superpowers`. Start a fresh session after changing the Kimi plugin.

### For Factory Droid, GitHub Copilot CLI, and Grok Build CLI

These remain marketplace-only distribution paths. This repository has no dedicated Maxi manifest for them; use the corresponding harness marketplace. Marketplace publication is external and is not verified by this repository's fast tier.

## Start here

- **New project?** Follow the [Quick Start](#quick-start) below — `/maxi:constitution`, then `/maxi:specify <feature>`.
- **Existing codebase?** Jump to [Onboarding an existing project](#onboarding-an-existing-project) — migrate your spec-kit specs, or reverse-engineer your code into spec baselines.

You don't have to memorize commands: describe what you want and maxi routes you to the right skill, or type the `/maxi:*` command explicitly. A constitution is required before the pipeline and the brownfield/ADR migrations, so **run `/maxi:constitution` first** — with one exception: spec-kit migrants run `/maxi:migrate-from-speckit`, which brings their existing constitution over.

## Quick Start

Your first feature, end to end:

```
/maxi:constitution                         # one-time: establish your project's principles
/maxi:specify add email + password login   # author + actual clarification     (→ clarified)
/maxi:plan                                 # technical plan + ADR proposals    (→ planned)
/maxi:tasks                                # checkbox task list                (→ tasked)
/maxi:analyze                              # 7-pass quality audit              (→ analyzed)
/maxi:implement                            # TDD execution + code review       (→ done)
```

Specify coordinates clarification automatically; request design validation to include planning and bounded review. Each command reads the previous artifacts and refuses to run if the spec is in the wrong phase — so the path is hard to get wrong. Artifacts land in `docs/maxi/` (see [Artifact Structure](#artifact-structure)).

## Pipeline Commands

Full reference for the forward pipeline:

| Command | Description |
|---|---|
| `/maxi:constitution` | Establish or amend project principles — required before any other command |
| `/maxi:specify` | Create and clarify one canonical spec; explicit design validation adds plan and bounded review |
| `/maxi:clarify` | Resolve open questions in a spec before planning |
| `/maxi:plan` | Generate a technical implementation plan from the spec |
| `/maxi:review` | Review the current spec and plan, writing only the report, without correction |
| `/maxi:tasks` | Extract a structured checkbox task list from the plan |
| `/maxi:analyze` | Run a 7-pass quality audit and stamp its readiness report (includes ADR alignment) |
| `/maxi:implement` | Require a current readiness contract, execute the task list, and transition the spec to `done` |

> Beyond the forward pipeline there are lifecycle commands (`/maxi:board`, `/maxi:park`, `/maxi:resume`, `/maxi:cancel`, `/maxi:revise`) and the migration utilities covered under [Onboarding an existing project](#onboarding-an-existing-project).

## Fixed Review Boundaries

`/maxi:x-develop` maps canonical Maxi `TNNN` tasks to an immutable SDD `Task N` projection. Upstream SDD owns task review, fix rounds, and the final implementation review. `/maxi:x-develop` is the sole incremental Maxi checkbox owner; `/maxi:implement` validates that every task is checked and alone persists `implementing → done`. Branch finishing starts only after Maxi has recorded `done`.

The 19 Maxi-native skills: 13 user-facing, 2 internal, 1 session, and 3 migration skills. The 10-state FSM remains unchanged. The three fixed review boundaries are design review after the normal plan write, readiness review in `/maxi:analyze` before implementation, and the upstream SDD final implementation review. They are gates, not statuses or automatic phase transitions.

A passing readiness review is valid only when `analysis.md` carries `maxi-readiness-v2` and its recorded structural spec/tasks hashes, exact plan hash, and `review_inputs_sha256` match the current artifacts and decision inputs; `/maxi:implement` verifies this with an explicit project root before every new or resumed dispatch and otherwise stops for `/maxi:analyze`.

`/maxi:review` dispatches the dedicated `skills/review/design-reviewer.md` artifact brief with the complete exact current `spec.md`, `plan.md`, and accepted ADRs named by `spec.md`'s `related_adrs`. It reserves a pending operation in `reviews/design-review.md` before dispatch and publishes reviewed evidence only after one exact terminal verdict. Task `Files` lists are expected primary edits rather than implementation allowlists; mechanical closure is nonblocking unless the reviewed design itself must change. A missing or stale approval stops `/maxi:tasks` before any write. Bare specify and spec-only creation coordinate author then actual clarification to `clarified`; explicit design validation and design revisions coordinate affected owners through `planned` plus a bounded review round. Owner-only calls return after their own write. Draft-only, edit-only and phase-only requests stop at the requested owner. Public `/maxi:review` is report-only, with no correction. Standalone initial planning retains one initial review; its nested dispatch is suppressed under a coordinator. Coordinated review reserves at most two passes in the existing report, corrects all first-pass findings once and reuses the reviewer where available; interruption never resets the allowance. No design operation invokes tasks, analyze or implement.

`/maxi:revise` offers the exceptional `specified` rollback only for a demonstrated source-spec gap. It resumes at `clarify` and never reruns `specify`.

## Artifact Structure

```
docs/
  maxi/
    constitution.md        # project principles (required by all skills)
    adr/                   # consent-gated Architecture Decision Records with direct spec links
      README.md            # auto-maintained index
      0001-slug.md         # NNNN-slug.md format
    specs/
      0001-my-feature/
        spec.md            # requirements, user stories, success criteria
        plan.md            # technical design and approach
        reviews/
          design-review.md # explicit review of the current spec and plan
        tasks.md           # checkbox task list extracted from plan
        analysis.md        # 7-pass quality audit output
```

## Architecture Decision Records

ADRs are proposed by internal Maxi workflows when they detect an architectural choice; you do not create them manually. You see the full draft and choose yes/no/edit before anything is written. Every newly written ADR holds a direct `spec` link to its creating spec, or `spec: null` when standalone.

An agent-proposed active-spec amendment may revise an accepted ADR when its direct `spec` link equals the current active spec slug and it has a matching `design_cycle`, including after a rollback from `done`, after you see the full amended ADR and exact diff and explicitly answer yes. A `done` rollback increments that cycle, so ADRs from an earlier conception use closed-spec supersession: create a new ADR that supersedes the old one. `/maxi:analyze` includes a Pass G that cross-checks ADRs against the constitution and each other.

## Status State Machine

Every `spec.md` carries a `status:` field in its YAML frontmatter. Skills enforce this order:

```
drafting → specified → clarified → planned → tasked → analyzed → implementing → done
```

Skipping or reversing a status is blocked by the skill that owns each transition.

## Vendored Superpowers Skills

maxi-superpowers vendors [superpowers v7.1.0](https://github.com/obra/superpowers) via git subtree: 15 upstream skills alongside 19 Maxi-native skills. All upstream skills are available as `maxi:<skill>` (e.g., `/maxi:brainstorming`, `/maxi:writing-plans`, `/maxi:diagnosing-superpowers`). The pipeline delegates to them where its contracts require it. Imported Native mode is not a Maxi completion path; Maxi implementation continues to use SDD.

## Onboarding an existing project

Two **non-destructive** paths bring an existing project onto maxi, depending on what you already have:

- **You use [github-spec-kit](https://github.com/github/spec-kit)** — `/maxi:migrate-from-speckit` does a one-shot migration: it copies your specs to `docs/maxi/specs/`, adds YAML frontmatter, infers status, and brings your constitution over. Originals in `specs/` and `.specify/` are never touched. (No separate `/maxi:constitution` needed — this provides it.)
- **You have code but no specs (brownfield)** — first run `/maxi:constitution` to establish principles (**required** — the next step refuses to run without it), then `/maxi:migrate-from-brownfield` reverse-engineers your code into faithful `spec.md` baselines (status `done`, `origin: reverse-engineered`), every requirement carrying a `file:line` reference. It discovers feature boundaries, lets you select which to document in waves, drafts an as-built spec per boundary, and adversarially verifies each draft against the code before you accept it.

After **either** path, optionally run `/maxi:migrate-adr` to bootstrap your ADR log — it imports existing ADRs (Nygard / MADR / plain Markdown) and discovers undocumented architectural decisions from your code, config, and git history.

Reverse-engineered baselines land at `done`; to change a documented feature later, run `/maxi:revise` on its spec to roll it back into the forward pipeline.

## Contributing

See [AGENTS.md](AGENTS.md) for contributor guidelines. Key rules:

- All new skills must be authored via `superpowers:writing-skills` — do not hand-write SKILL.md files.
- Do not hand-edit files under `skills/` that originate from superpowers. Run `scripts/sync-superpowers.sh` to re-sync after a version bump.
- Run `bash tests/run-all.sh` before committing — all checks must pass.

Design-operation behavior is checked against a byte-verified installed Codex snapshot with `bash tests/integration/run-codex-design-test.sh [initial|revision|boundaries|v7|all|case-name]` (default `all`; exact case names are in [cases.json](tests/integration/design-cases/cases.json)), also included in `bash tests/run-all.sh --integration`. It requires a clean checkout, authenticated Codex and jq. Each invocation has a 600-second deadline; fixed answers resume the same non-ephemeral session only after their declared question pattern matches a completed turn. The `v7` group covers intent-driven intake, an approved design, interview opt-out and draft-only creation. Fixtures and runtime homes remain in external temporary directories, with paths, snapshots and transcripts retained under `.superpowers/sdd/integration/`.

The checker joins actual reviewer allocations and follow-ups with reservation evidence and checks fixture writes. Each case declares its builder count separately: fresh non-draft creation expects one, while revisions, drafts and owner-only planning expect zero. A builder requires a returned harness identity joined to a distinct child session, that child's completed full installed-prompt read, and its full canonical-spec read at the event time before clarification. Exact full-file `cat` and bounded Python `Path.read_text()` forms are recognized; echo-only, partial or truncated output cannot count. Later author corrections may change the spec body. Builders grant no review dispatch or reservation. Unknown dispatch schemas, missing owner evidence, authentication failures and timeouts fail as incomplete evidence. Static fault tests cover second rejection, stale inputs, malformed results and reviewer loss; these are not live review proof. Inspect retained product questions for necessity; counts alone do not establish quality. A verified bounded stop is distinct from approved design and elapsed measurements imply no promised speedup.

## License

MIT
