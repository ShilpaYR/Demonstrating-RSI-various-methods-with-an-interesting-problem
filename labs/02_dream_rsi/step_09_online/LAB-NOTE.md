# LAB-NOTE 10.09

* **Prediction:** a replay winner *could* lose online. I guessed P1 would still win by a smaller margin.
* **Observation:** P0 (baseline) won on fresh fly-ash work: evaluation MAE 4.48 vs 5.07. My guess was wrong.
* **Explanation:** the w/b feature includes fly ash in the binder, which is the physically relevant quantity for fly-ash mixes. The history task (no fly ash) could not reveal that advantage, because there ash = 0 and the feature carries less information.
* **Limit:** one fresh task and two candidates per arm. The tie-level gap in the history (0.13 MPa) was never strong evidence to begin with.
