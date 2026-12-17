# English OCR

`OCREngine` uses PaddleOCR 3.8 with its Paddle inference engine and the English model. Engine initialization is lazy, so the application can start and report OCR failures without taking down its background process. Test code can inject an engine and does not need to download models.

PaddleOCR downloads its pretrained model files on first use unless configured with local model paths. A first launch therefore needs network access; the model files are not included in the source tree or installer yet.

PaddleOCR returns recognized text lines and rectangular boxes. The adapter splits English words and estimates each word's horizontal box from its character span within the line. This keeps coordinates usable for cursor matching, though spacing estimates are less precise for proportional fonts. Confidence filtering defaults to 0.5.