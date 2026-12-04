import argparse
import os
import re
import time
from collections.abc import Mapping, Sequence
from typing import Any


Point = tuple[int, int]
OCRData = Mapping[str, Sequence[str | int]]


class TesseractExecutableNotFoundError(RuntimeError):
    pass


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", text.casefold())


def _find_text_center(target: str, data: OCRData) -> Point | None:
    target_words = _words(target)
    if not target_words:
        raise ValueError("target must contain at least one word")

    lines: dict[tuple[int, int, int, int], list[tuple[str, int, int, int, int]]] = {}
    for index, value in enumerate(data["text"]):
        words = _words(str(value))
        if not words:
            continue

        key = (
            int(data["page_num"][index]),
            int(data["block_num"][index]),
            int(data["par_num"][index]),
            int(data["line_num"][index]),
        )
        box = (
            int(data["left"][index]),
            int(data["top"][index]),
            int(data["width"][index]),
            int(data["height"][index]),
        )
        lines.setdefault(key, []).extend((word, *box) for word in words)

    for tokens in lines.values():
        for start in range(len(tokens) - len(target_words) + 1):
            match = tokens[start : start + len(target_words)]
            if [token[0] for token in match] != target_words:
                continue

            left = min(token[1] for token in match)
            top = min(token[2] for token in match)
            right = max(token[1] + token[3] for token in match)
            bottom = max(token[2] + token[4] for token in match)
            return (left + right) // 2, (top + bottom) // 2

    return None


def _load_ocr_tools() -> tuple[Any, Any]:
    try:
        import pyautogui
        import pytesseract
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "OCR dependencies are missing. Install them with `uv sync`."
        ) from error

    tesseract_cmd = os.getenv("TESSERACT_CMD")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    return pyautogui, pytesseract


def find_text(target: str) -> Point | None:
    """Return the screen center of the first matching OCR phrase, if found."""
    if not _words(target):
        raise ValueError("target must contain at least one word")

    pyautogui, pytesseract = _load_ocr_tools()
    screenshot = pyautogui.screenshot()
    try:
        data = pytesseract.image_to_data(
            screenshot,
            output_type=pytesseract.Output.DICT,
        )
    except pytesseract.TesseractNotFoundError as error:
        raise TesseractExecutableNotFoundError(
            "Tesseract is not installed or is not on PATH. Install it with "
            "`winget install --id UB-Mannheim.TesseractOCR --exact`, or set "
            "TESSERACT_CMD to the full path of tesseract.exe."
        ) from error

    return _find_text_center(target, data)


def click_text(target: str, delay: float = 3.0) -> Point | None:
    """Wait, find target text on screen, and click its center if found."""
    if not _words(target):
        raise ValueError("target must contain at least one word")
    if delay < 0:
        raise ValueError("delay must be non-negative")

    pyautogui, _ = _load_ocr_tools()
    time.sleep(delay)
    position = find_text(target)
    if position is None:
        return None

    pyautogui.click(*position)
    return position


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find visible text with OCR and click its center."
    )
    parser.add_argument("target", help='text to find, for example "New message"')
    parser.add_argument(
        "--del" \
        "
        
        " \
        "ay",
        type=float,
        default=3.0,
        help="seconds to wait before scanning (default: 3)",
    )
    args = parser.parse_args()
    if args.delay < 0:
        parser.error("--delay must be non-negative")

    try:
        position = click_text(args.target, delay=args.delay)
    except TesseractExecutableNotFoundError as error:
        parser.exit(2, f"Error: {error}\n")

    if position is None:
        print(f"Text not found: {args.target}")
        return 1

    print(f"Clicked {args.target!r} at ({position[0]}, {position[1]}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())








































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































