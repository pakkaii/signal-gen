# commit only this folder; $1 = what
cd "$(git rev-parse --show-toplevel)" && git add studies/c_pso && n=$(git diff --cached -- studies/c_pso | grep -ciE 'ka[i]ji|gm[a]il|App[D]ata'); [ "$n" = 0 ] || { echo "names found: $n"; exit 1; }
git -c user.name="pakkaii" -c user.email="pakkaii@users.noreply.github.com" commit -q -m "Pakistan State Oil: $1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" -- studies/c_pso && git log --oneline -1
