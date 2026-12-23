#!/usr/bin/env bash
# Bump vendored superpowers to a new tag, then re-sync skills.
set -euo pipefail

TAG="${1:?usage: bash scripts/bump-superpowers.sh <tag>}"
UPSTREAM="https://github.com/obra/superpowers.git"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [[ $# == 3 && -d "$2" ]]; then
  source_repo="$(cd "$2" && pwd -P)"
  export GIT_ALLOW_PROTOCOL=file
  revision="$(git -C "$source_repo" rev-parse --verify "refs/tags/$TAG^{commit}")"
  [[ "$revision" == "$3" ]] || exit 2
  old="$(git rev-parse HEAD:vendor/superpowers)"
  git diff --quiet HEAD -- vendor/superpowers skills || exit 2
  git -C "$source_repo" diff --binary --no-renames "$old" "$revision" |
    git apply --index --directory=vendor/superpowers
  [[ "$(git write-tree --prefix=vendor/superpowers/)" == "$(git -C "$source_repo" rev-parse "$revision^{tree}")" ]] || exit 2
elif [[ $# == 1 ]]; then
  echo "Pulling superpowers $TAG from $UPSTREAM ..."
  # fetch.tagOpt=--no-tags stops the internal `git fetch` from auto-following and
  # importing every upstream superpowers tag (v3.x–v6.x) into this repo's tag
  # namespace — which would otherwise pollute it and get pushed by `git push --tags`.
  git -c fetch.tagOpt=--no-tags subtree pull --prefix=vendor/superpowers "$UPSTREAM" "$TAG" --squash

  revision="$(git rev-parse --verify FETCH_HEAD^{commit})"
else
  exit 2
fi
echo "Syncing skills ..."
bash "$SCRIPT_DIR/sync-superpowers.sh"

echo "Updating VENDORED.md ..."
bash "$SCRIPT_DIR/_update-vendored-md.sh" "$TAG" "$(date +%Y-%m-%d)"

[[ "$revision" =~ ^[0-9a-f]{40}$ ]] || exit 2
sed -i.bak "s/^Source revision:.*/Source revision: $revision/" VENDORED.md
rm VENDORED.md.bak
echo "Done. Remember to commit: git add vendor/superpowers skills/ VENDORED.md && git commit -m 'chore: bump superpowers to $TAG'"
