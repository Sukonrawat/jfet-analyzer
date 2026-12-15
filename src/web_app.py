"""Flask web UI for JFET Analyzer (Lab 05).

Wraps the existing validated model/solver modules. No equations here.
Run:
    python3 src/web_app.py
Then open http://127.0.0.1:5005
"""

from __future__ import annotations

import io
import base64
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, request

# allow running as `python3 src/web_app.py` from repo root
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from jfet_model import shockley_id, transfer_curve
from plot_transfer import build_transfer_figure
from self_bias import SelfBiasResult, solve_self_bias

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))


def _f(name: str, default: float) -> float:
    raw = (request.form.get(name) or "").strip()
    if raw == "":
        return default
    return float(raw)


def _plot_transfer_png(idss_ma: float, vp_v: float, bias: SelfBiasResult | None) -> str:
    fig = build_transfer_figure(idss_ma=idss_ma, vp_v=vp_v, bias=bias)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


@app.get("/")
def index():
    return render_template("index.html", result=None, error=None, form=_defaults())


def _defaults():
    return {
        "idss": "8", "vp": "-4", "vgs": "-2",
        "vdd": "15", "rd": "2", "rs": "1",
    }


@app.post("/analyze")
def analyze():
    form = {k: (request.form.get(k) or "").strip() for k in ["idss", "vp", "vgs", "vdd", "rd", "rs"]}
    result = None
    error = None
    try:
        idss = _f("idss", 8.0)
        vp = _f("vp", -4.0)
        vgs = _f("vgs", -2.0)
        vdd = _f("vdd", 15.0)
        rd = _f("rd", 2.0)
        rs = _f("rs", 1.0)

        # transfer point (may raise for invalid scope)
        point = shockley_id(idss, vp, vgs)

        # curve samples (VP..0)
        points = transfer_curve(idss, vp, steps=40)
        table = [{"vgs": round(p.vgs_v, 3), "id": round(p.id_ma, 4), "status": p.status} for p in points]

        # self-bias
        bias = solve_self_bias(vdd, rd, rs, idss, vp)

        # plot
        plot_b64 = _plot_transfer_png(idss, vp, bias)

        result = {
            "idss": idss, "vp": vp, "vgs": vgs,
            "vdd": vdd, "rd": rd, "rs": rs,
            "point_id": point.id_ma,
            "point_status": point.status,
            "table": table,
            "bias": {
                "idq_ma": bias.idq_ma, "vgsq_v": bias.vgsq_v, "vdsq_v": bias.vdsq_v,
                "vs_v": bias.vs_v, "vd_v": bias.vd_v,
                "status": bias.status, "message": bias.message,
            },
            "plot_b64": plot_b64,
            "saturation_limit": (bias.vgsq_v - vp) if bias.status != "NO_PHYSICAL_ROOT" else None,
        }
    except Exception as e:
        error = str(e)
        # still show the form values
    return render_template("index.html", result=result, error=error, form=form)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5005"))
    app.run(host="127.0.0.1", port=port, debug=False)
