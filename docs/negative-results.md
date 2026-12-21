# Preserved negative controls and setup observations

- Formal cache setup first pointed to a path outside the workspace package root, then encountered the missing shallow ProofWidgets release tag. The repaired runner uses module names and explicitly verifies the pinned release tag.
- The initial negative proof fixture used rational decision reduction which did not unfold to a decision. The repaired negative controls reduce three false propositions explicitly and require the kernel to report each false, not merely any failure.
- Preflight caught a duplicate function argument in the experiment harness before publication. The budget argument is now explicit and independently exercised by the graph unknown-budget control.
- Equal cardinality, equal incomplete invariants, nontransitive tolerance, deficient observation and unsupported questions remain visible rather than being normalized into positive claims.
