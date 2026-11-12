# Branch decision (written after A, before B and C)

Baseline A has selection MAE 15.79 MPa; its worst slice is 'high_strength>50MPa' (MAE 27.79). Proposed two siblings that test different explanations.

- **B** (parent A): `linear/domain` - Median ignores every input. Try the cheapest model that uses inputs, with materials-science features (water/binder ratio, log age) so a linear model can bend with Abrams' law.
- **C** (parent A): `tree/raw` - Alternative hypothesis: the interactions are better captured by a non-linear learner on the raw inputs, with no hand-made features.
