# Outer rule (fixed)

The fixed OUTER researcher (executable rule, declared in OUTER-RULE.md).

1. Find DRAFT operators whose candidate was superseded and never used as an IMPROVE parent.
2. Remove the earliest such draft, except the median baseline (kept as a sanity anchor).
3. Truncate/pad to the outer budget so parent and child spend the same number of fits.


**Applied to the 10.13 trace:** D:linear (step 2, MAE 9.231) was superseded and never used as a parent, so it is removed; the IMPROVE operator now runs one fit earlier.

* Parent R0 (3 fits): `['D:median', 'D:linear', 'D:tree']`
* Child R1 (3 fits): `['D:median', 'D:tree', 'I:domain']`
