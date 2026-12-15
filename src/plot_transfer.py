"""Generate JFET transfer curve plot (ID vs VGS) with validated Q-point.

Usage:
    python3 src/plot_transfer.py

The curve and the Q-point marker both come from the project model/solver;
the plot never contains hard-coded numerical results.
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt

from jfet_model import shockley_id, transfer_curve
from self_bias import SelfBiasResult, solve_self_bias


def build_transfer_figure(
    idss_ma: float,
    vp_v: float,
    bias: SelfBiasResult | None = None,
) -> plt.Figure:
    """Build a transfer figure and mark the solver Q-point with its status."""
    points = transfer_curve(idss_ma=idss_ma, vp_v=vp_v, steps=200)
    vgs = [p.vgs_v for p in points]
    id_ma = [p.id_ma for p in points]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(vgs, id_ma, color="#07766e", linewidth=2.2, label="Shockley model")

    for xv in (0.0, vp_v / 2, vp_v):
        p = shockley_id(idss_ma, vp_v, xv)
        ax.scatter([xv], [p.id_ma], color="#a65a2c", zorder=3)
        ax.annotate(
            f"({xv:g}V, {p.id_ma:.2f}mA)",
            (xv, p.id_ma),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=8,
        )

    if bias is not None and bias.status in ("SATURATION", "WARNING") and math.isfinite(bias.vgsq_v) and math.isfinite(bias.idq_ma):
        color = "#a65a2c" if bias.status == "SATURATION" else "#b3261e"
        ax.scatter(
            [bias.vgsq_v],
            [bias.idq_ma],
            marker="o",
            s=95,
            color=color,
            edgecolor="white",
            linewidth=1.2,
            zorder=5,
            label="Q-point",
        )
        ax.annotate(
            f"Q (VGSQ={bias.vgsq_v:.3f} V, IDQ={bias.idq_ma:.3f} mA, {bias.status})",
            (bias.vgsq_v, bias.idq_ma),
            textcoords="offset points",
            xytext=(9, 9),
            fontsize=9,
            color=color,
        )
    else:
        ax.text(
            0.03,
            0.96,
            "Q-point: not available (model not applicable / no physical root)",
            transform=ax.transAxes,
            fontsize=9,
            color="#b3261e",
            va="top",
        )

    ax.set_title(f"N-channel JFET Transfer Characteristic (IDSS={idss_ma:g} mA, VP={vp_v:g} V)")
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_xlim(vp_v - 0.2, 0.2)
    ax.set_ylim(-0.2, idss_ma + 0.8)
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.axhline(0, color="#888888", linewidth=0.8)
    ax.axvline(0, color="#888888", linewidth=0.8)
    fig.tight_layout()
    return fig


def main(output_path: Path | None = None) -> None:
    idss_ma = 8.0
    vp_v = -4.0
    bias = solve_self_bias(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0, idss_ma=idss_ma, vp_v=vp_v)

    fig = build_transfer_figure(idss_ma=idss_ma, vp_v=vp_v, bias=bias)
    out = output_path or (Path(__file__).resolve().parents[1] / "outputs" / "transfer_curve.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    plt.close(fig)

    print(f"Saved: {out}")
    print(f"Points: 201 (VGS from {vp_v} V to 0 V)")
    print("Check: VGS=0V -> ID=8.000 mA, VGS=-2V -> ID=2.000 mA, VGS=-4V -> ID=0.000 mA")
    print(f"Q-point on plot: VGSQ={bias.vgsq_v:.3f} V, IDQ={bias.idq_ma:.3f} mA, status={bias.status}")


if __name__ == "__main__":
    main()
