# ΦEquivalence · exact relationships and evidence

The same observation is not the same object. The same invariant is not proof of isomorphism. ΦEquivalence keeps identity, value equality, transformations, approximation, observation, counterexamples and independently replayed certificates separate.

## Offline observatory

Extract the offline candidate and run `python -m http.server 8765 --bind 127.0.0.1 --directory observatory`. Open http://127.0.0.1:8765/. Try **Invariance** for a matching-but-incomplete invariant, or **Verification** to export a known PEC and see an unsupported claim stay UNKNOWN. The browser displays frozen exact fixtures; it does not validate unseen uploaded proofs.

## Python reference, no runtime dependencies

From source run `python -m phiequivalence capabilities`. Commands include compare, transform, invariant, reconstruct, compose, partition, counterexample, certify, verify, replay and benchmark. Data inputs are bounded strict JSON, and output files are created only when explicitly requested with `--out`, without overwriting.

```sh
python -m unittest discover -s tests -v
python -m phiequivalence benchmark
python -m phiequivalence certify examples/value-question.json --out compared.pec.json
python -m phiequivalence verify compared.pec.json
```

For the pinned formal gate see [R09](docs/r09-verification.md); for a browser source build run `npm --prefix web ci --ignore-scripts` then `npm --prefix web test` and `npm --prefix web run build`. Published workflows test only. [R10 scope](docs/r10-confluence.md) documents local PhiLemma/Fibfinity369 replay, benchmark receipts and limitations. The nine pillars and security boundaries are in the [charter](docs/charter.md).

No proof of BSD or other unresolved conjecture; no overbroad automation, cryptographic research, production integration or peer writes. Mathematical evidence is not operational authority.
