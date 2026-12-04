# Screen text clicking

`ocr.py` can find visible text with OCR and click the center of the matching
word or phrase. For example, to wait three seconds and click “New message”:

```powershell
uv sync
uv run python ocr.py "New message"
```

Install the Tesseract OCR application separately (the Python package alone is
not enough):

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact
```

Restart PowerShell after installation, then run the example above. If Tesseract
is installed but not on `PATH`, set its executable path before running:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
uv run python ocr.py "New message"
```

`click_text("New message")` is also available to import from Python; it returns
the clicked `(x, y)` position, or `None` when no match is found.
`find_text("New message")` returns the position without clicking.