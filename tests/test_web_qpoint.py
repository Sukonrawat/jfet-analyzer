"""Tests for Q-point evidence shown with the web transfer plot."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from web_app import app  # noqa: E402


class WebQPointTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = app.test_client()

    def _post(self, vdd: str) -> str:
        response = self.client.post(
            "/analyze",
            data={"idss": "8", "vp": "-4", "vgs": "-2", "vdd": vdd, "rd": "2", "rs": "1"},
        )
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def test_web_shows_validated_qpoint_caption_for_j4(self) -> None:
        body = self._post("15")
        self.assertIn(
            "Q-point บนกราฟ: VGSQ=-2.000 V, IDQ=2.000 mA (SATURATION)",
            body,
        )

    def test_web_shows_warning_qpoint_caption_for_j5(self) -> None:
        body = self._post("6")
        self.assertIn("WARNING", body)
        self.assertIn("Q-point บนกราฟ: VGSQ=-2.000 V, IDQ=2.000 mA (WARNING)", body)


if __name__ == "__main__":
    unittest.main()
