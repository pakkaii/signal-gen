#!/bin/bash
# commit.sh "message": commits this folder only, after a check for personal details
cd "$(dirname "$0")/../.." && git add studies/c_kimberly_clark_mexico && n=$(git diff --cached -- studies/c_kimberly_clark_mexico | grep -ciE "$(printf 'kai%s|gm%s|App%s' ji ail Data)"); echo "personal details: $n"; [ "$n" = 0 ] || exit 1
git -c user.name="pakkaii" -c user.email="pakkaii@users.noreply.github.com" commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" -- studies/c_kimberly_clark_mexico && git log --oneline -1
