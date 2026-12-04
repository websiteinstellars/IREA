"""Browser glue: run the CDH Health Check and return a JSON summary for the page."""
import io
import json
import contextlib

import cdh_health_check as h


def _rate(c):
    base = c["base"]
    metric = (c["affected"] / base if base else 0) if c["unit"] == "%" else c["affected"]
    if c["direction"] == "Higher is better":
        r = "Green" if metric >= c["green"] else "Amber" if metric >= c["amber"] else "Red"
    else:
        r = "Green" if metric <= c["green"] else "Amber" if metric <= c["amber"] else "Red"
    return metric, r, {"Green": 100, "Amber": 50, "Red": 0}[r]


def run(paths, label, out):
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        actions, treatments, ep, cp, mode, closer = h.load(paths)
        checks, af, tf, pr = h.run_checks(actions, treatments, ep, cp, closer)
        h.build(label, out, actions, treatments, checks, af, tf, pr, mode)
    rows = []
    for c in checks:
        metric, r, sc = _rate(c)
        rows.append({"id": c["id"], "dim": c["dim"], "title": c["title"], "affected": c["affected"],
                     "base": c["base"], "unit": c["unit"], "metric": metric, "rating": r, "score": sc,
                     "examples": c["examples"], "fix": c["fix"]})
    dims = []
    for d, w in h.DIMENSION_WEIGHTS:
        sc = [r["score"] for r in rows if r["dim"] == d]
        s = sum(sc) / len(sc) if sc else 0
        dims.append({"dim": d, "weight": w, "score": s,
                     "rating": "Green" if s >= 75 else "Amber" if s >= 50 else "Red"})
    overall = round(sum(x["score"] * x["weight"] for x in dims) / sum(x["weight"] for x in dims))
    band = "Healthy" if overall >= 75 else "Needs attention" if overall >= 50 else "At risk"
    issues = {}
    for a in actions:
        issues[a["_issue"]] = issues.get(a["_issue"], 0) + 1
    return json.dumps({"overall": overall, "band": band, "dims": dims, "checks": rows,
                       "actions": len(actions), "treatments": len(treatments),
                       "flagged": sum(1 for a in actions if af.get(a["_idx"])),
                       "issues": issues, "log": log.getvalue()})
