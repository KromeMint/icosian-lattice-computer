Retest exactly the two still-sealed fresh v0.9.4 inputs, using the same
width cap 2^21 and terminal lifted gap cap 2^42. The v0.9.4 witness
commitment is inherited unchanged; no witness is revealed before either
policy finishes. At each width shell, recursively absorb every new prime
power threshold <= W, making M_W=lcm(1..W). Test the seed overlap at each
shell. Once the last shell is reached (or seed closes), use one folded
scan at that scale under the original terminal gap cap. This is a second
policy on the same samples, not new random distinct trials. No historical
known input is included in this retest.
