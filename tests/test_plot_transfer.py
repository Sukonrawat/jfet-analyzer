"""Tests for Q-point validation markers on the JFET transfer plot."""

from __future__ import annotations

import io
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import plot_transfer  # noqa: E402
from self_bias import solve_self_bias  # noqa: E402


class TransferPlotQPointTest(unittest.TestCase):
    def test_qpoint_marker_and_annotation_for_saturation_case(self) -> None:
        builder = getattr(plot_transfer, "build_transfer_figure", None)
        self.assertTrue(callable(builder), "build_transfer_figure must exist")

        bias = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        fig = builder(8.0, -4.0, bias)
        ax = fig.axes[0]

        marked = any(
            math.isclose(float(x), -2.0, abs_tol=1e-6)
            and math.isclose(float(y), 2.0, abs_tol=1e-6)
            for offsets in (collection.get_offsets() for collection in ax.collections)
            for x, y in offsets
        )
        self.assertTrue(marked, "Q-point marker at (VGSQ=-2 V, IDQ=2 mA) is missing")

        texts = [text.get_text() for text in ax.texts]
        self.assertTrue(
            any("Q" in text and "SATURATION" in text and "-2.000" in text and "2.000" in text for text in texts),
            f"Q-point validation annotation is missing: {texts!r}",
        )

    def test_qpoint_annotation_shows_warning_status(self) -> None:
        builder = getattr(plot_transfer, "build_transfer_figure", None)
        self.assertTrue(callable(builder), "build_transfer_figure must exist")

        bias = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
        fig = builder(8.0, -4.0, bias)
        texts = [text.get_text() for text in fig.axes[0].texts]

        self.assertTrue(any("WARNING" in text for text in texts), f"WARNING annotation is missing: {texts!r}")

    def test_cli_main_reports_valid_qpoint(self) -> None:
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "curve.png"
            try:
                with redirect_stdout(output):
                    plot_transfer.main(output_path=out)
            except TypeError as exc:
                self.fail(f"plot main must run with an output path: {exc}")
            self.assertTrue(out.exists(), "plot main must save the PNG")

        self.assertIn(
            "Q-point on plot: VGSQ=-2.000 V, IDQ=2.000 mA, status=SATURATION",
            output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()
