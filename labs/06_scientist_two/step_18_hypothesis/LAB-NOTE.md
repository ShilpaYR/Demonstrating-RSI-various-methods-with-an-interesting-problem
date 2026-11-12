# LAB-NOTE 10.18

* **Prediction:** reject if the gain is < 10% or the ≤ 7-day slice does not improve.
* **Observation:** 9.23 → 6.03 MPa (−34.7%). The ≤ 7-day slice fell from 10.81 to 4.61.
* **Explanation:** the log-age feature captures the steep early strength gain, and the w/b ratio captures Abrams' law. Both are shapes that a linear model on raw quantities cannot form.
* **Limit:** row-level split. 10.20 shows that most selection rows share a mix design with training rows.
