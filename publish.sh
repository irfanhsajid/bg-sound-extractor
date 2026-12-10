#!/usr/bin/env bash
# Create the repo on the personal GitHub account and push this project.
# Run once:   bash publish.sh
set -e
REPO="bg-sound-extractor"
ACCOUNT="irfanhsajid"

# Use the personal gh profile, not the office one.
[ -f "$HOME/personal/env.sh" ] && source "$HOME/personal/env.sh"

WHO=$(gh api user --jq .login)
[ "$WHO" = "$ACCOUNT" ] || { echo "gh is logged in as '$WHO', expected '$ACCOUNT'."; \
  echo "Run: source ~/personal/env.sh && gh auth login"; exit 1; }
echo "==> gh account: $WHO"

[ -d .git ] || { git init -q -b main; echo "==> git init"; }
echo "==> identity: $(git config user.email)"

git add -A
git diff --cached --quiet || git commit -qm "Background sound extractor: desktop app, CLI and docs"
echo "==> committed"

if gh repo view "$ACCOUNT/$REPO" >/dev/null 2>&1; then
  echo "==> repo already exists on GitHub"
  git remote get-url origin >/dev/null 2>&1 || \
    git remote add origin "git@github-personal:$ACCOUNT/$REPO.git"
else
  gh repo create "$ACCOUNT/$REPO" --private --source=. --remote=origin \
    --description "Extract background music and vocals from any video link or audio file"
  echo "==> repo created"
fi

git push -u origin main
echo
echo "Done:  https://github.com/$ACCOUNT/$REPO"
