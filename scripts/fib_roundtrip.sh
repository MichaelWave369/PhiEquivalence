#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
dir=$(mktemp -d)
sha=32f34994b5d45f6fdb311466b1225ae5ca7e985e
git -C "$dir" init -q
git -C "$dir" fetch -q --no-tags --depth=1 https://github.com/MichaelWave369/Fibfinity369.git "$sha"
git -C "$dir" checkout -q --detach FETCH_HEAD
test "$(git -C "$dir" rev-parse HEAD)" = "$sha"
(cd "$dir"; python -m fibfinity369.interop relationship > "$dir/obligation.json")
cd "$root"
python -m phiequivalence.fib_adapter < "$dir/obligation.json" > "$dir/receipt.json"
python - "$dir/receipt.json" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]))
assert c["receipt"]["verification"]=="CHECKED" and c["receipt"]["verdict"]=="REFUTED_IN_SCOPE" and c["authority"]=="none"
print(json.dumps(c,sort_keys=True))
PY
