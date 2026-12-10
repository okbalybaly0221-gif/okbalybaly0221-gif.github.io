#!/usr/bin/env bash
# Publish Seoul Glow Edit to GitHub Pages.
#
#   ./tools/deploy.sh                       # default repo: <owner>.github.io
#   ./tools/deploy.sh seoul-glow-edit       # project repo (site at /seoul-glow-edit/)
#
# Requires: git, gh, authenticated as the repository owner, and a repository that
# already exists and has Pickle (or this machine) connected with write access.
set -euo pipefail

OWNER="okbalybaly0221-gif"
REPO="${1:-seoul-beauty-note}"
BRANCH="main"

cd "$(dirname "$0")/.."

git add -A
git commit -m "Update Seoul Glow Edit" >/dev/null 2>&1 || true
git branch -M "$BRANCH"

git remote remove origin >/dev/null 2>&1 || true
git remote add origin "https://github.com/$OWNER/$REPO.git"
git push -u origin "$BRANCH"

echo "Pushed to https://github.com/$OWNER/$REPO"

# Enable Pages (idempotent: ignore "already enabled" responses).
printf '{"source":{"branch":"%s","path":"/"}}' "$BRANCH" \
  | gh api -X POST "repos/$OWNER/$REPO/pages" --input - >/dev/null 2>&1 || true
printf '{"cname":"seoulbeautynote.com","source":{"branch":"%s","path":"/"}}' "$BRANCH" \
  | gh api -X PUT "repos/$OWNER/$REPO/pages" --input - >/dev/null 2>&1 || true

echo "Pages: $(gh api "repos/$OWNER/$REPO/pages" --jq '.html_url' 2>/dev/null || echo 'enable it in Settings → Pages')"
