# Unit tests

Run the unit suite from the repository root after installing `requirements.txt`:

```powershell
python -m unittest discover -s tests/unit -v
```

The suite covers cursor tracking and region selection, OCR result parsing, translation handling, application lifecycle, and tray behavior.

Cursor positions, OCR results, and translation providers are mocked or injected. The unit tests do not move the physical cursor, download OCR models, or send translation requests.
