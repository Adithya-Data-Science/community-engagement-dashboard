# Portfolio owner review

This project was created with substantial AI assistance. Before using it on a résumé, reproduce and review the work, perform your own experiments, and document your contribution.

1. Run the training and test commands in README.md. Examine the initial, intermediate and final results.
2. Compare the initial 39.2% one-pixel shift accuracy with the augmented MLP result. Explain the failure and why augmentation helps.
3. Try one new training-side experiment (e.g., a different augmentation or validation threshold). Keep the existing results and record your version separately. Do not present the reused exploratory test as a newly independent validation dataset.
4. Inspect weight quantization (int8 weights, float scales/biases) and JavaScript inference. Load several held-out examples, draw new digits and try blank/uncertain input.
5. Change one economics assumption in src/business_case.py and explain how the modeled result changes. Distinguish hypothetical costs from measured accuracy.
6. Write your own short interpretation of limitations and next validation steps. No actual device benchmark, Samsung affiliation or market validation is claimed.
7. Be prepared to explain your own review, experiments and AI assistance honestly in an interview.
