# LAB-NOTE 10.13

* **Prediction:** changing the operator order can change the result, because IMPROVE acts on the current best.
* **Observation:** R0 retained tree/domain (5.227 MPa) after 4 fits. Each step improved on the last. The reordered replay hit UNKNOWN at linear/domain.
* **Explanation:** the trace shows the gain came in two kinds: model family (linear → tree, −3.1 MPa) and domain features on the best model (−0.9 MPa).
* **Limit:** one task, one seed, four fits. The operator vocabulary is tiny compared with AIDE's code-writing agent.
