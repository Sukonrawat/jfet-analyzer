"""Generate JFET transfer curve plot (ID vs VGS).

Usage:
    python3 src/plot_transfer.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from jfet_model import transfer_curve


def main() -> None:
    idss_ma = 8.0
    vp_v = -4.0
    points = transfer_curve(idss_ma=idss_ma, vp_v=vp_v, steps=200)

    vgs = [p.vgs_v for p in points]
    id_ma = [p.id_ma for p in points]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(vgs, id_ma, color="#07766e", linewidth=2.2, label="Shockley model")
    ax.scatter([0, -2, -4], [8, 2, 0], color="#a65a2c", zorder=3, label="check points")
    ax.set_title("N-channel JFET Transfer Characteristic (IDSS=8 mA, VP=-4 V)")
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_xlim(vp_v - 0.2, 0.2)
    ax.set_ylim(-0.2, idss_ma + 0.8)
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.axhline(0, color="#888888", linewidth=0.8)
    ax.axvline(0, color="#888888", linewidth=0.8)

    out = Path(__file__).resolve().parents[1] / "outputs" / "transfer_curve.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)
    print(f"Saved: {out}")
    print(f"Points: {len(points)} (VGS from {vp_v} V to 0 V)")
    print("Check: VGS=0V -> ID=8.000 mA, VGS=-2V -> ID=2.000 mA, VGS=-4V -> ID=0.000 mA")


if __name__ == "__main__":
    main()
