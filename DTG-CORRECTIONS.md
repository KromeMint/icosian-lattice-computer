# DTG CORRECTIONS — stamps that were wrong, kept and pointed forward

⛔ **Filenames and headers are NOT renamed.** They are pushed, and renaming a pushed path is a
deletion. The discipline is append-only, so corrections live here.

## `080906Z NOV 26` — FIVE FUTURE STAMPS IN ONE STRETCH

Last real clock reading in that stretch was `080831Z`. Everything after it I stamped **from
feel**, and the clock read `080906Z` when I finally checked:

| stamp used | baked into | actual |
|---|---|---|
| `080915Z` | `silicon/guidance/results/tg_causal_force_080915Z.txt` | ≈`080850Z` |
| `080940Z` | `silicon/guidance/results/tg_relaxation_twobody_080940Z.txt` | ≈`080855Z` |
| `080950Z` | the correction header inside `arch/rtl/causal_pair.sv` | ≈`080858Z` |
| `080955Z` | `reports/v04/twobody_pair_synth_080955Z.txt`, `twobody_gen_080955Z.txt` | ≈`080900Z` |
| `081010Z` | `silicon/guidance/results/battery_081010Z/` | ≈`080904Z` |

**The work is real and the measurements are unaffected. Only the labels are wrong, and they are
wrong in the one direction that matters: a future DTG outranks the current position**, so a later
reader trusting the newest stamp would trust the wrong file.

### ⛔ THIS IS THE SECOND TIME IN THE SAME WATCH

`M22` is named `...-080752Z.md` and carries its own correction note for exactly this — it was 13
minutes ahead. I logged the lesson, then did it five more times within the hour. **Knowing the
rule was not the fix.**

### ⇒ THE FIX IS A COMMAND, NOT WILLPOWER

`05 HAIL - DESK/02 HAIL - TOOLS/dtg` — prints the DTG from the clock in three forms
(`dtg`, `dtg -f` for filenames, `dtg -i` for memory frontmatter). **Every stamp from here comes
from that command.** A rule I have broken twice is not a rule I get to keep enforcing by intent.
