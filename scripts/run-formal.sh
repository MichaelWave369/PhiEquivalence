#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../formal"
test "$(lean --version | grep -c '4.19.0.*6caaee842e94')" = 1
python - <<'PY'
import json,subprocess
from pathlib import Path
data=json.loads(Path("lake-manifest.json").read_bytes())
for d in data["packages"]:
 p=Path(".lake/packages",d["name"])
 got=subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"],text=True).strip()
 assert got==d["rev"],(p,got)
 assert not subprocess.check_output(["git","-C",str(p),"status","--porcelain","--untracked-files=no"],text=True).strip()
PY
work=$(mktemp -d)
trap 'rm -f "$work/formal.txt" "$work/negative.txt"; rmdir "$work"' EXIT
lake env lean -E warning Equivalence.lean | tee "$work/formal.txt"
python ../scripts/check_formal.py "$work/formal.txt" Equivalence.lean
if lake env lean --stdin < BadClaims.lean.txt > "$work/negative.txt" 2>&1; then
  echo 'Incorrect propositions unexpectedly accepted' >&2; exit 1
fi
cat "$work/negative.txt"
test "$(grep -c 'error:' "$work/negative.txt")" = 3
test "$(grep -c 'is false' "$work/negative.txt")" = 3
