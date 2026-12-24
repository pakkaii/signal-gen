#!/bin/sh
# commit only this folder; commit.sh "message"
cd "$(dirname "$0")/../.." || exit 1
git add studies/c_tan_chong_motor
n=$(git diff --cached -- studies/c_tan_chong_motor | grep -ciE 'kai''ji|gma''il|App''Data'); echo "private words: $n"; [ "$n" = 0 ] || exit 1
git -c user.name="pakkaii" -c user.email="pakkaii@users.noreply.github.com" commit -q -m "Tan Chong Motor: $1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" -- studies/c_tan_chong_motor && git log --oneline -1
