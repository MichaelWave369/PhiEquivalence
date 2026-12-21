# PHI369-EQV-001 · Charter and compatibility

Baseline `616e7675bf27bad38de5dfffe596c50f3b11d003`, public `MichaelWave369/PhiEquivalence`, MIT `LICENSE` only, one branch, no open PRs, no existing workflow, no native auto-merge setting enabled. No prior implementation behavior to migrate.

## Nine pillars

Identity, Transformation, Invariance, Correspondence, Reconstruction, Composition, Recursion, Observation, Verification. The PEC label is retained; “PhiEquivalence Certificate” is a proposed expansion, not recovered canon.

## Rules of evidence

A necessary invariant is not a completeness theorem. Approximation is not transitive in general. Prototype claims are explicit and scope-bound. Preserve provenance independently of semantic equality. Exact arithmetic is bounded and never silently replaced with floating point. A checker validates the requested relation rather than promoting another. SHA-256 is used solely as an integrity checksum; it does not authenticate, grant permissions, or prove a proposition.

## Threat model

Untrusted data, duplicate keys, ambiguous numbers, oversized finite domains, deep maps, malicious methods, stale or substituted scope, and unsafe export are refused. No untrusted expression execution, pickle, source code or shell parsing in the reference runtime. No operations on external repos, worker dispatch, secret access, real state deduplication or deployment. Non-goals include solving BSD and other open conjectures, and claims about cryptographic hardness.

## Implementation ladder

R00 foundation, R01 exact objects, R02 typed transformations, R03 invariants, R04 correspondence, R05 reconstruction, R06 composition, R07 bounded recursion, R08 observers, R09 independent PEC plus formal reasoning, R10 offline observatory and portable closeout. Linux/Windows CI must pass for each exact head. Read-only ecosystem pins establish reference provenance, not live integration. Formal results require a separately observed kernel; see the [official Lean toolchain documentation](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Managing-Toolchains-with-Elan/).

JSON scopes include an explicit schema, canonical UTF-8, sorted keys, no duplicates or noninteger JSON numbers, and capped sizes/depth. R00 exposes only wire/capabilities. Deterministic output does not imply correctness or identity authentication.
