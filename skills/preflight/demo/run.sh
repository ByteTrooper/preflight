#!/usr/bin/env bash
# Show preflight catching a real break, then passing after the one-line fix.
# The demo repository is never modified: the fix is applied to a scratch copy.
set -u

here="$(cd "$(dirname "$0")" && pwd)"
check="$here/../scripts/check.py"
demo="$here/stranger-demo"

echo "1. The demo repository, as a stranger would find it:"
python3 "$check" "$demo"
broken=$?
echo
if [ "$broken" -ne 1 ]; then
  echo "demo FAILED: expected exit 1 from the broken README, got $broken"
  exit 1
fi

scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
cp -R "$demo" "$scratch/repo"
sed -i 's|tools/serve\.py|tools/server.py|' "$scratch/repo/README.md"

echo "2. The same repository after fixing the one line the report named:"
python3 "$check" "$scratch/repo"
fixed=$?
echo
if [ "$fixed" -ne 0 ]; then
  echo "demo FAILED: expected exit 0 after the fix, got $fixed"
  exit 1
fi

echo "demo ok: the break was caught, and the fix cleared it."
