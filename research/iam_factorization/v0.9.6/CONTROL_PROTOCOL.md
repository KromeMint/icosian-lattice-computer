After the two plane trials and before the concealed sample witness reveal,
replay the fresh public 127-bit N using the frozen v0.9.5 golden
envelope engine (commit 8265ed55a96d564823a8665d622216628b0e3066).
Use lift width 2^21, actual terminal folded width sqrt(2^38)=2^19,
per-plane gap cap 2^38 and identical address-space guard/backend.
No original prime factors/ranks are supplied. This is a matched
known-public-input comparison, not a new blind trial. The plane result
was already known when this diagnostic was added.
