"""N-channel JFET transfer characteristic (Shockley model).

Units convention for this project:
- IDSS in mA
- VP in V (negative for N-channel, VP = VGS(off) < 0)
- VGS in V
- ID result in mA

Model (valid when VP <= VGS <= 0):
    ID = IDSS * (1 - VGS/VP)^2
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TransferPoint:
    vgs_v: float
    id_ma: float
    status: str  # VALID / CUTOFF


def validate_device_params(idss_ma: float, vp_v: float) -> None:
    if idss_ma <= 0:
        raise ValueError("IDSS must be > 0 mA")
    if vp_v >= 0:
        raise ValueError("VP must be < 0 V for an N-channel JFET (use VP = VGS(off) < 0)")


def shockley_id(idss_ma: float, vp_v: float, vgs_v: float) -> TransferPoint:
    """Return ID (mA) for one VGS value with model-status handling."""
    validate_device_params(idss_ma, vp_v)

    if vgs_v > 0:
        raise ValueError("VGS > 0 is outside this lab's N-channel Shockley model scope")
    if vgs_v <= vp_v:
        # At/beyond pinch-off the ideal model gives ~0 current.
        return TransferPoint(vgs_v=vgs_v, id_ma=0.0, status="CUTOFF")

    id_ma = idss_ma * (1 - (vgs_v / vp_v)) ** 2
    return TransferPoint(vgs_v=vgs_v, id_ma=id_ma, status="VALID")


def transfer_curve(idss_ma: float, vp_v: float, steps: int = 100) -> list[TransferPoint]:
    """Generate points from VP to 0 V (inclusive) for plotting/calculation."""
    validate_device_params(idss_ma, vp_v)
    if steps < 2:
        raise ValueError("steps must be >= 2")

    points: list[TransferPoint] = []
    for i in range(steps + 1):
        vgs = vp_v + (0.0 - vp_v) * (i / steps)  # VP -> 0
        points.append(shockley_id(idss_ma, vp_v, vgs))
    return points
