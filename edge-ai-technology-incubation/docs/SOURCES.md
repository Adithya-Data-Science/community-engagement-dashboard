# Research inputs and attribution

1. scikit-learn, [load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html): 1,797 8×8 digit images with pixel intensities 0–16, a copy of the UCI Optical Recognition of Handwritten Digits test-set data. The original dataset is credited to E. Alpaydin and C. Kaynak, [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), DOI: 10.24432/C50P49. This project imports the dataset through scikit-learn; 10 illustrative held-out examples are attributed here. These samples are public data, not user inputs.
2. Google ML Kit, [Digital ink recognition](https://developers.google.com/ml-kit/vision/digital-ink-recognition/): documented Android/iOS offline handwriting and gesture recognition. Used as competitive context, not as an assertion of performance comparison.
3. Model weight quantization here is a simple independently implemented per-output-channel symmetric int8 scheme; scales, biases and arithmetic remain floating point. It is not a vendor runtime benchmark or TensorFlow Lite integration.

All scenario values and milestone targets are explicitly illustrative design choices, not published market statistics. No actual organization, vendor, or university is claimed as a partner.
