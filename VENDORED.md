# Vendored Dependencies

## superpowers

- **Upstream**: https://github.com/obra/superpowers
- **Pinned version**: v7.1.0
- **Subtree prefix**: vendor/superpowers/
- **Last synced**: 2026-12-23
- **Skills synced**: run `scripts/sync-superpowers.sh` after any bump

To bump: `bash scripts/bump-superpowers.sh <new-tag>`

Source revision: 522986dabe61efd8bee711a6ffe30df679cf6195

Offline from the repository root with a local clone containing both trees, run `bash scripts/bump-superpowers.sh TAG LOCAL_CLONE FULL_COMMIT`. The offline import stages the verified subtree without merging.

## Maxi 2.11 compatibility

The [package inventory](skills/using-maxi/superpowers.json) lists all 15 callable upstream commands, their private files and the license. The clone and flattened packages ship the same full trees. Hosts with directory discovery can expose every entry point. Only Maxi owns project activation. No separate upstream plugin is needed. The installed verifier and review delivery helper require Python 3. Decision indexing also requires Ruby with Psych and JSON. Managed publication currently requires readable Codex host journals.

Before release, run `python3 tests/integration/upgrade-cases/test-switch.py` in a checkout with the v2.10.0 tag. This offline regression uses actual readers, synthetic review verdicts and real Git histories. It complements native qualification.

- Paused v2 projections and approved full-coverage reports remain readable. Preserve the ignored workspace and physical path. Never redispatch a pending design pass without its original evidence.
- Review packages now include complete commit messages. A 2.10 terminal reader rejects a 2.11 receipt. Restore the matching installation to verify it. Use a fresh final review for an incompatible range package.
- Roll back the entire package, pin, inventory and adapters together. Restore a pristine paused copy only on a disposable project.
