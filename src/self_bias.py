"""N-channel JFET self-bias DC operating point solver.

Units convention:
- VDD in V
- RD, RS in kOhm
- IDSS in mA
- VP in V (negative)
- currents returned in mA, voltages in V

DC relations (IG ~ 0, gate returned to ground through RG):
- VG ~ 0
- VS = ID * RS
- VGS = VG - VS = -ID * RS
- VD = VDD - ID * RD
- VDS = VDD - ID * (RD + RS)

Shockley (valid when VP <= VGS <= 0): ID = IDSS * (1 - VGS/VP)^2
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from jfet_model import validate_device_params


@dataclass(frozen=True)
class SelfBiasResult:
    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    vs_v: float
    vd_v: float
    status: str
    message: str


def _quadratic_roots(a: float, b: float, c: float) -> list[float]:
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    if math.isclose(disc, 0.0, abs_tol=1e-12):
        return [-b / (2 * a)]
    sqrt_disc = math.sqrt(disc)
    return [(-b - sqrt_disc) / (2 * a), (-b + sqrt_disc) / (2 * a)]


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> SelfBiasResult:
    validate_device_params(idss_ma, vp_v)
    if vdd_v <= 0:
        raise ValueError("VDD must be > 0 V")
    if rd_kohm < 0 or rs_kohm <= 0:
        raise ValueError("RD must be >= 0 kOhm and RS must be > 0 kOhm for self-bias")

    # Substitute VGS = -ID*RS (with ID in mA, RS in kOhm => volts)
    # into Shockley: ID = IDSS*(1 - VGS/VP)^2 = IDSS*(1 + ID*RS/VP)^2
    # => IDSS*(RS/VP)^2 * ID^2 + (2*IDSS*RS/VP - 1) * ID + IDSS = 0
    a = idss_ma * (rs_kohm / vp_v) ** 2
    b = 2 * idss_ma * (rs_kohm / vp_v) - 1
    c = idss_ma

    roots = _quadratic_roots(a, b, c)
    # Physical root for N-channel Shockley region: VP <= VGS <= 0 and ID >= 0
    candidates = []
    for id_ma in roots:
        vgs_v = -id_ma * rs_kohm
        if id_ma >= -1e-9 and (vp_v - 1e-9) <= vgs_v <= 1e-9:
            candidates.append((id_ma, vgs_v))

    if not candidates:
        return SelfBiasResult(
            idq_ma=float("nan"),
            vgsq_v=float("nan"),
            vdsq_v=float("nan"),
            vs_v=float("nan"),
            vd_v=float("nan"),
            status="NO_PHYSICAL_ROOT",
            message=(
                "No physical root found in VP <= VGS <= 0. "
                "Check parameters or model assumptions."
            ),
        )

    # choose the root with smaller |VGS| magnitude ambiguity resolved by range;
    # for valid self-bias there should be one physical root.
    idq_ma, vgsq_v = min(candidates, key=lambda t: abs(t[0]))
    # prefer the one inside open interval when both appear due to numeric edge
    if len(candidates) > 1:
        inside = [(i, v) for i, v in candidates if (vp_v + 1e-9) < v < -1e-9]
        if len(inside) == 1:
            idq_ma, vgsq_v = inside[0]
        else:
            # deterministic: choose root with VGS closer to 0 but still valid
            idq_ma, vgsq_v = max(candidates, key=lambda t: t[1])

    idq_ma = max(0.0, idq_ma)
    vs_v = idq_ma * rs_kohm
    vd_v = vdd_v - idq_ma * rd_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    # Saturation (pinch-off) condition for N-channel JFET: VDS >= VGS - VP
    saturation_limit = vgsq_v - vp_v
    if vdsq_v < -1e-9:
        return SelfBiasResult(
            idq_ma=idq_ma,
            vgsq_v=vgsq_v,
            vdsq_v=vdsq_v,
            vs_v=vs_v,
            vd_v=vd_v,
            status="WARNING",
            message=(
                f"VDSQ is negative ({vdsq_v:.3f} V). "
                "Circuit/model assumptions are not valid for this operating point."
            ),
        )

    if vdsq_v + 1e-9 < saturation_limit:
        return SelfBiasResult(
            idq_ma=idq_ma,
            vgsq_v=vgsq_v,
            vdsq_v=vdsq_v,
            vs_v=vs_v,
            vd_v=vd_v,
            status="WARNING",
            message=(
                "Shockley/saturation assumption not satisfied: "
                f"VDSQ={vdsq_v:.3f} V < VGSQ-VP={saturation_limit:.3f} V. "
                "Model not applicable (possible ohmic/triode region) — not a reliable Q-point."
            ),
        )

    return SelfBiasResult(
        idq_ma=idq_ma,
        vgsq_v=vgsq_v,
        vdsq_v=vdsq_v,
        vs_v=vs_v,
        vd_v=vd_v,
        status="SATURATION",
        message="Saturation condition satisfied (VDS >= VGS - VP).",
    )
