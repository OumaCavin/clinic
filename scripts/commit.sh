#!/usr/bin/env bash
#
# Commit helper for the Cavin Otieno Medical Clinic repository.
#
# Usage:
#   ./scripts/commit.sh "feat(appointments): store booking requests in the database"
#
# The identity is set in the repository local configuration so it overrides
# any global setting, and the message is validated against the conventional
# commit format before the commit is created.

set -euo pipefail

cd "$(dirname "$0")/.."

MESSAGE="${1:-}"

if [ -z "$MESSAGE" ]; then
    echo "Usage: $0 \"<type>(<scope>): <description>\"" >&2
    exit 1
fi

if ! printf '%s' "$MESSAGE" | grep -Eq '^(feat|fix|docs|style|refactor|perf|test|build|ci|chore)\([a-z0-9-]+\): .+'; then
    echo "The commit message does not follow the <type>(<scope>): <description> format." >&2
    echo "Example: feat(appointments): store booking requests in the database" >&2
    exit 1
fi

git config user.name "OumaCavin"
git config user.email "cavin.otieno012@gmail.com"

git add -A
git commit -m "$MESSAGE"

echo "Committed: $MESSAGE"
