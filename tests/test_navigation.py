import os
import unittest
from unittest.mock import patch

import main


class NavigationConfirmationTests(unittest.TestCase):
    def test_unverified_local_url_is_not_opened(self) -> None:
        with (
            patch("builtins.input", return_value="open an unknown site"),
            patch("builtins.print"),
            patch("main.ask_local", return_value="https://example.invalid"),
            patch(
                "main.check_url",
                return_value=("connection_failed", "DNS lookup failed"),
            ),
            patch("main.gemini_navigation", return_value=None),
            patch("main.webbrowser.open") as open_url,
        ):
            main.main()

        open_url.assert_not_called()

    def test_gemini_unverified_url_is_not_returned(self) -> None:
        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}),
            patch("main.genai.Client"),
            patch(
                "main.ask_gemini",
                return_value={"status": "resolved", "url": "https://example.invalid"},
            ),
            patch(
                "main.check_url",
                return_value=("connection_failed", "DNS lookup failed"),
            ),
            patch("builtins.print"),
        ):
            result = main.gemini_navigation("open an unknown site")

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
