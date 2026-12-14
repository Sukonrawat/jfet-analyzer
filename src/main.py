"""CLI demo for JFET transfer + self-bias analysis.

Run:
    python3 src/main.py
"""

from __future__ import annotations

from jfet_model import shockley_id
from self_bias import solve_self_bias


def fmt(v: float) -> str:
    return f"{v:.3f}"


def show_transfer() -> None:
    idss = 8.0  # mA
    vp = -4.0   # V
    print("=== JFET Transfer (N-channel) ===")
    print(f"IDSS={idss} mA, VP={vp} V")
    for vgs in [0.0, -1.0, -2.0, -3.0, -4.0]:
        p = shockley_id(idss, vp, vgs)
        print(f"VGS={vgs:g} V -> ID={fmt(p.id_ma)} mA ({p.status})")
    print()


def show_self_bias_case(title: str, vdd: float, rd: float, rs: float, idss: float, vp: float) -> None:
    print(f"=== {title} ===")
    print(f"Input: VDD={vdd} V, RD={rd} kOhm, RS={rs} kOhm, IDSS={idss} mA, VP={vp} V")
    r = solve_self_bias(vdd, rd, rs, idss, vp)
    if r.status == "NO_PHYSICAL_ROOT":
        print(f"Status: {r.status}")
        print(f"Message: {r.message}")
        print()
        return
    print(f"IDQ={fmt(r.idq_ma)} mA, VGSQ={fmt(r.vgsq_v)} V, VDSQ={fmt(r.vdsq_v)} V")
    print(f"VD={fmt(r.vd_v)} V, VS={fmt(r.vs_v)} V")
    print(f"Status: {r.status}")
    print(f"Message: {r.message}")
    print()


def main() -> None:
    show_transfer()
    # J4 (normal)
    show_self_bias_case("Self-Bias Q-point (J4)", vdd=15.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0)
    # J5 (model warning)
    show_self_bias_case("Self-Bias Warning Case (J5)", vdd=6.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0)


if __name__ == "__main__":
    main()
