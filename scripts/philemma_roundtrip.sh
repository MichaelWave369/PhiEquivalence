#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
dir=$(mktemp -d)
sha=548a55cd24540b4b7741bd5e245c0e9b9923367d
git -C "$dir" init -q
git -C "$dir" fetch -q --depth=1 --no-tags https://github.com/MichaelWave369/PhiLemma.git "$sha"
git -C "$dir" checkout -q --detach FETCH_HEAD
test "$(git -C "$dir" rev-parse HEAD)" = "$sha"
cd "$root"
python - "$dir" <<'PY'
import sys
from pathlib import Path
from phiequivalence.adapters import fixture_polynomial
from phiequivalence.wire import canonical
for name,flag in (("equal",True),("different",False)):
 Path(sys.argv[1],name+".philem").write_bytes(canonical(fixture_polynomial(flag)["source"]))
PY
cd "$dir"
python -m philemma build equal.philem -o equal.json
python -m philemma verify equal.json --source equal.philem
set +e
python -m philemma build different.philem -o different.json
b=$?
python -m philemma verify different.json --source different.philem
v=$?
set -e
test "$b" = 2 && test "$v" = 2
printf 'Exact local PhiLemma positive and negative replay verified: %s\n' "$sha"
