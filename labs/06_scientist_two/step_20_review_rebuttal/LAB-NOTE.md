# LAB-NOTE 10.20

* **Prediction:** the leakage criticism is testable. Both models get worse on unseen mixes, and boosting's advantage shrinks but survives.
* **Observation:** 72.3% of selection rows shared a recipe with training rows. On the grouped split, boosting went from 3.53 to 3.84 MPa and kept a 35.6% advantage (rule: ≥ 10%).
* **Explanation:** some of the row-split accuracy came from recognising known recipes, but most of the boosting advantage comes from genuinely learning the mix–strength relationship.
* **Limit:** the grouped and row splits partition the same 824 rows with different partition sizes, so the 9% optimism is an estimate. One seed only.
