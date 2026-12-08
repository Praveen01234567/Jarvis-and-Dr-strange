# Kannada OCR reliability patch

Apply this on branch `kannada-reader-prod-rc1` from the repository root:

1. Copy `apply_kannada_ocr_patch.py` into the root beside `kannada_vision_ai.html`.
2. Run `python apply_kannada_ocr_patch.py`.
3. Review `git diff`, test the page, then commit the change on this branch only.

The patch adds a touch-friendly crop selector for bold printed Kannada text, grayscale/contrast preprocessing, and a Tesseract engine-confidence display clearly labelled as not accuracy. The existing manual verification gate remains in place.

This is a source patch, not a deployment. It has not been tested against your workbook photos or on iPhone Safari here. It does not add a verified dictionary, translation API, or a more accurate OCR model.
