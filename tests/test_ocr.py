import unittest
from unittest.mock import Mock, patch

from ocr import (
    TesseractExecutableNotFoundError,
    _find_text_center,
    find_text,
)


def make_data(
    words: list[str],
    boxes: list[tuple[int, int, int, int]],
    line_nums: list[int] | None = None,
) -> dict:
    return {
        "text": words,
        "page_num": [1] * len(words),
        "block_num": [1] * len(words),
        "par_num": [1] * len(words),
        "line_num": line_nums or [1] * len(words),
        "left": [box[0] for box in boxes],
        "top": [box[1] for box in boxes],
        "width": [box[2] for box in boxes],
        "height": [box[3] for box in boxes],
    }


class FindTextCenterTests(unittest.TestCase):
    def test_phrase_center_uses_only_matching_words(self) -> None:
        data = make_data(
            ["Inbox", "New", "message", "Settings"],
            [(0, 0, 30, 10), (100, 20, 30, 10), (135, 20, 50, 10), (300, 20, 50, 10)],
        )

        self.assertEqual(_find_text_center("new MESSAGE", data), (142, 25))

    def test_phrase_must_match_whole_words_on_the_same_line(self) -> None:
        data = make_data(
            ["New", "message"],
            [(100, 20, 30, 10), (135, 30, 50, 10)],
            [1, 2],
        )

        self.assertIsNone(_find_text_center("new message", data))
        self.assertIsNone(
            _find_text_center("message", make_data(["Messages"], [(0, 0, 60, 10)]))
        )
        self.assertIsNone(
            _find_text_center("message", make_data(["Messages"], [(0, 0, 60, 10)]))
        )

    def test_missing_tesseract_has_actionable_error(self) -> None:
        pyautogui = Mock()
        pyautogui.screenshot.return_value = object()
        pytesseract = Mock()
        pytesseract.TesseractNotFoundError = FileNotFoundError
        pytesseract.image_to_data.side_effect = FileNotFoundError

        with patch("ocr._load_ocr_tools", return_value=(pyautogui, pytesseract)):
            with self.assertRaisesRegex(
                TesseractExecutableNotFoundError, "TESSERACT_CMD"
            ):
                find_text("message")


if __name__ == "__main__":
    unittest.main()
