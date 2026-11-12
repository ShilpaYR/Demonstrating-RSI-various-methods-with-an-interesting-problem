# LAB-NOTE 10.08

* **Prediction:** replay cannot decide whether a brand-new model family would win; P1 (tree-first) wins replay.
* **Observation:** P1 won (5.513 vs 5.638) with 0 new fits. D returned UNKNOWN. Removing C from a copy of the history flipped the winner to P0.
* **Explanation:** replay only reorders access to evidence that already exists. When the evidence changes, the ranking changes, even though nothing about the real world changed.
* **Limit:** two fixed two-step policies over a three-node tree. The winning margin (0.13 MPa) is tiny and comes from 92 selection rows, which is exactly the overfitting risk the lab warns about.
