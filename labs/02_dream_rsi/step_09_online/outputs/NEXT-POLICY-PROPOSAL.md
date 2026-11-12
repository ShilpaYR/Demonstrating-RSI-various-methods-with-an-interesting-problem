# Next-policy proposal (UNEXECUTED)

Written after the online comparison. It is **not** part of this result.

* Observation: the online winner `P0` retained `linear/domain`;
  its worst selection slice on fly-ash concrete is `high_strength>50MPa` (MAE 7.25 MPa, n=15).
* Proposal P2: `median/raw -> tree/raw -> forest/domain` (spend a third unit on an ensemble with
  water/binder and log-age features, which should help early-age fly-ash mixes).
* Why it needs a NEW confirmation set: P2 was designed after looking at this fly-ash run. Testing it on the same
  fly-ash rows would reuse the evidence that motivated it. It must be frozen and run on a task neither
  replay nor this online run has seen (see the `dream_loop` extension, which does exactly this).
