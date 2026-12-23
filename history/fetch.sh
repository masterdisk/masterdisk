#!/usr/bin/env bash
# Writes the last year of contributions to days.json for history.py.
set -euo pipefail
here=$(dirname "$0")
gh api graphql -f login="$1" -f query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' \
  --jq '{unit:"contributions",days:[.data.user.contributionsCollection.contributionCalendar.weeks[].contributionDays[]|[.date,.contributionCount]]}' > "$here/fresh.json"
# Without private contributions switched on, GitHub returns far fewer. Keep the old picture then.
total() { jq '[.days[][1]] | add' "$1"; }
if (( $(total "$here/fresh.json") * 2 < $(total "$here/days.json") )); then
  echo "Only $(total "$here/fresh.json") contributions visible. Turn on private contributions in your profile settings."
  exit 0
fi
mv "$here/fresh.json" "$here/days.json"
