#!/usr/bin/env python3
"""
CDH Health Check - automated scan of a Pega CDH Action Catalog export.

Usage:
    python cdh_health_check.py <ActionCatalog.xlsx> [-o <output.xlsx>]
    python cdh_health_check.py <dump1.zip> <dump2.zip> ... [-o <output.xlsx>]
    python cdh_health_check.py <folder with the dumps> [-o <output.xlsx>]

Input : EITHER the Action Catalog export from Next-Best-Action Designer (.xlsx)
        with the sheets Action Properties, Treatment Details, Engagement Policies
        and Contact Policies,
        OR the Pega dataset JSON dumps (Embed-NameValuePair_CatalogAction*.zip, or
        their data.json files): CatalogActionProperties,
        CatalogActionTreatmentProperties, CatalogActionEngagementPolicies and
        (optional) CatalogActionContactPolicies.
Output: a workbook with Summary, Check Results, Action Findings,
        Treatment Findings and Policy Findings sheets. Ratings and scores are
        live formulas, so thresholds and weights can be tuned in the workbook.

Requires: pandas, openpyxl (pip install pandas openpyxl)
"""
import argparse
import glob
import json
import zipfile
import collections
import datetime as dt
import difflib
import os
import re
import statistics
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# --------------------------------------------------------------------------- #
# Configuration (edit to suit a client)                                        #
# --------------------------------------------------------------------------- #
SALES_ISSUES = {"acquire", "sales", "grow", "crosssell", "upsell"}
CONSENT_PATTERN = re.compile(r"consent|opt_?in|optout|opt_?out|donotcontact|\bdnc\b|marketingpref", re.I)
# Pairs of boolean properties that should never both be true for one customer.
EXCLUSIVE_TRUE_PAIRS = [("IsProspect", "IsCustomerActive")]
OUTBOUND_CHANNELS = {"SMS", "Push", "WhatsApp", "Email", "Viber", "DirectMail", "Outbound"}
FUZZY_MATCH = 0.85

DIMENSION_WEIGHTS = [
    ("Eligibility and guardrails", 0.20),
    ("Consent and contact fatigue", 0.20),
    ("Channel and treatment coverage", 0.15),
    ("Arbitration and AI learning", 0.15),
    ("Catalog hygiene", 0.10),
    ("Content completeness", 0.10),
    ("Strategic balance", 0.10),
]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def blank(v):
    return v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == ""


def split_channels(v):
    return [c for c in str(v or "").split(",") if c.strip()] if not blank(v) else []


# --------------------------------------------------------------------------- #
# Parsing                                                                      #
# --------------------------------------------------------------------------- #
def records(df, field_col, value_col, keep_cols=()):
    """Turn a long Field/Value sheet into one dict per record.
    A record starts whenever the sheet's first field name appears again."""
    if df.empty:
        return []
    first = df[field_col].iloc[0]
    out, cur = [], None
    for _, r in df.iterrows():
        f = r[field_col]
        if blank(f):
            continue
        if f == first or cur is None:
            cur = {k: r[k] for k in keep_cols}
            out.append(cur)
        if f not in cur:
            cur[f] = r[value_col]
    return out


# JSON dataset dumps -> the same columns as the Excel export
JSON_DATASETS = {
    "CatalogActionProperties": ("Action Properties",
        {"pyActionName": "Action", "pyName": "Field", "pyValue": "Value", "pyRuleType": "Type"}),
    "CatalogActionTreatmentProperties": ("Treatment Details",
        {"pyActionName": "Action", "pyChannelGroup": "Channel Group", "pyChannelID": "Channel ID",
         "pyRuleName": "Treatment", "pyName": "Field", "pyValue": "Value"}),
    "CatalogActionEngagementPolicies": ("Engagement Policies",
        {"pyActionName": "Action", "pyName": "Type", "pyLogic": "Logic", "pyValue": "Conditions"}),
    "CatalogActionContactPolicies": ("Contact Policies",
        {"pyActionName": "Action", "pyName": "Type", "pyValue": "Policies"}),
}


def _dataset_name(label, manifest=""):
    m = re.search(r"dataset name:\s*(\w+)", manifest)
    if m and m.group(1) in JSON_DATASETS:
        return m.group(1)
    for k in sorted(JSON_DATASETS, key=len, reverse=True):
        if k.lower() in label.lower():
            return k
    return None


def _json_lines(text):
    text = text.strip()
    if text.startswith("["):
        return json.loads(text)
    return [json.loads(l) for l in text.splitlines() if l.strip()]


def load_json_dumps(paths):
    """Read dataset dumps (zip, data.json or folders of them) into Excel-shaped frames."""
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(glob.glob(os.path.join(p, "**", "*.zip"), recursive=True))
            files += sorted(glob.glob(os.path.join(p, "**", "data.json"), recursive=True))
        else:
            files.append(p)
    frames = {}
    for f in files:
        if f.lower().endswith(".zip"):
            with zipfile.ZipFile(f) as z:
                names = z.namelist()
                manifest = next((z.read(n).decode("utf-8", "ignore") for n in names
                                 if n.upper().endswith("MANIFEST.MF")), "")
                data = next((n for n in names if n.lower().endswith(".json")), None)
                if not data:
                    continue
                text = z.read(data).decode("utf-8-sig")
        else:
            folder = os.path.dirname(os.path.abspath(f))
            mf = glob.glob(os.path.join(folder, "META-INF", "MANIFEST.*"))
            manifest = open(mf[0], encoding="utf-8", errors="ignore").read() if mf else ""
            text = open(f, encoding="utf-8-sig").read()
        ds = _dataset_name(f, manifest)
        if not ds:
            print(f"Skipping {f}: not a recognised CatalogAction dataset")
            continue
        sheet, cols = JSON_DATASETS[ds]
        rows = [{c: ("" if r.get(k) is None else str(r.get(k))) for k, c in cols.items()} for r in _json_lines(text)]
        frames[sheet] = pd.DataFrame(rows, columns=list(cols.values()))
        print(f"Loaded {ds}: {len(rows)} records")
    return frames


def load(paths):
    if isinstance(paths, str):
        paths = [paths]
    if len(paths) == 1 and paths[0].lower().endswith((".xlsx", ".xlsm", ".xls")):
        xl = pd.read_excel(paths[0], sheet_name=None, dtype=str, keep_default_na=False)
    else:
        xl = load_json_dumps(paths)
    need = ["Action Properties", "Treatment Details", "Engagement Policies"]
    missing = [s for s in need if s not in xl]
    if missing:
        sys.exit(f"Input is missing: {', '.join(missing)}")
    ap = xl["Action Properties"]
    td = xl["Treatment Details"]
    ep = xl["Engagement Policies"]
    cp = xl.get("Contact Policies", pd.DataFrame(columns=["Action", "Type", "Policies"]))

    actions = records(ap, "Field", "Value", keep_cols=("Action",))
    for i, a in enumerate(actions):
        a["_idx"] = i
        # the action's identifier (path) as exported; treatments point at it from their own Action column
        a["_path"] = a.get("Action") if not blank(a.get("Action")) else a.get("pxIdentifier", "")
        a["_name"] = a.get("pyName", "")
        a["_issue"] = a.get("pyIssue", "")
        a["_group"] = a.get("pyGroup", "")
        a["_in"] = split_channels(a.get("InboundChannels"))
        a["_out"] = split_channels(a.get("OutboundChannels"))

    treatments = records(td, "Field", "Value", keep_cols=("Action", "Channel Group", "Channel ID", "Treatment"))

    # Engagement policies: each action's block ends with the rule type that occurs
    # exactly once per action (the global customer rule). Fall back to the Action column.
    ep = ep[ep["Type"].astype(str).str.strip() != ""]
    counts = ep["Type"].value_counts()
    closer = next((t for t, c in counts.items() if c == len(actions)), None)
    blocks = []
    if closer:
        cur = []
        for _, r in ep.iterrows():
            cur.append(r)
            if r["Type"] == closer:
                blocks.append(cur)
                cur = []
        mode = "block"
    if not closer or len(blocks) != len(actions):
        mode = "column"
        by = collections.defaultdict(list)
        for _, r in ep.iterrows():
            by[str(r["Action"]).rstrip("/").split("/")[-1]].append(r)
        blocks = [by.get(a["_name"], []) for a in actions]
    for a, b in zip(actions, blocks):
        a["_policies"] = b
        a["_conds"] = "\n".join(str(r["Conditions"]) for r in b)

    cp = cp.dropna(how="all")
    cp = cp[cp["Type"].astype(str).str.strip() != ""] if "Type" in cp else cp
    return actions, treatments, ep, cp, mode, closer


# --------------------------------------------------------------------------- #
# Checks                                                                       #
# --------------------------------------------------------------------------- #
def run_checks(actions, treatments, ep, cp, global_type):
    n_act = len(actions)
    n_trt = len(treatments)
    act_flags = collections.defaultdict(list)    # idx -> [(check id, detail)]
    trt_flags = collections.defaultdict(list)
    policy_rows = []                              # (action, check, finding, detail)
    checks = []

    def add(cid, dim, title, affected, base, unit, direction, green, amber, examples, fix):
        checks.append(dict(id=cid, dim=dim, title=title, affected=affected, base=base, unit=unit,
                           direction=direction, green=green, amber=amber,
                           examples="; ".join(examples[:8]) + (" ..." if len(examples) > 8 else ""),
                           fix=fix))

    def flag(a, cid, detail):
        act_flags[a["_idx"]].append((cid, detail))

    # ---- treatment -> action mapping
    # The catalog's own mapping is trusted: a treatment belongs to the action named in its Action
    # column. Only a treatment whose Action is blank (or not in the catalog) falls back to its name.
    by_path = {}
    for a in actions:
        if not blank(a["_path"]):
            by_path.setdefault(norm(a["_path"]), a)
    by_key = {norm(a["_name"]): a for a in actions}
    keys = list(by_key)

    def by_name(t):
        k = norm(t.get("Treatment", ""))
        if k in by_key:
            return by_key[k], "exact"
        best = difflib.get_close_matches(k, keys, n=1, cutoff=FUZZY_MATCH)
        return (by_key[best[0]], "approx") if best else (None, "")

    for t in treatments:
        p = t.get("Action")
        if not blank(p) and norm(p) in by_path:
            t["_action"], t["_match"] = by_path[norm(p)], "Action column"
            continue
        act, how = by_name(t)
        why = "Action column blank" if blank(p) else "Action not in catalog"
        if act is not None:
            t["_action"], t["_match"] = act, f"Name{' (approx.)' if how == 'approx' else ''} ({why})"
        else:
            t["_action"], t["_match"] = None, f"None (orphan: {why.lower()}, no name match)"
    for a in actions:
        a["_trt"] = [t for t in treatments if t.get("_action") is a]
        a["_tch"] = {t.get("Channel ID", "") for t in a["_trt"]}

    # 1.1 duplicate names
    names = collections.Counter(a["_name"] for a in actions)
    dups = [n for n, c in names.items() if c > 1]
    for a in actions:
        if a["_name"] in dups:
            flag(a, "1.1", "")
    add("1.1", "Catalog hygiene", "Duplicate action names across groups", len(dups), None, "count",
        "Lower is better", 0, 2, dups, "Rename or merge duplicates so reporting and models are not split.")

    # 1.2 treatments that point at no action: the Action column names one that is not in the catalog,
    # or is blank/unknown and the treatment name matches no action either
    bad = [t for t in treatments
           if t["_action"] is None or t["_match"].endswith("(Action not in catalog)")]
    for t in bad:
        trt_flags[id(t)].append(("1.2", t["_match"]))
    add("1.2", "Catalog hygiene", "Treatments that do not point at an action in the catalog (orphans)",
        len(bad), n_trt, "%", "Lower is better", 0, 0.05, [t.get("Treatment", "") for t in bad],
        "Point each treatment at its action (fill or correct its Action); delete true orphans.")

    # 1.3 missing description / benefits
    miss = [a for a in actions if blank(a.get("ShortDescription")) or blank(a.get("Benefits"))]
    for a in miss:
        flag(a, "1.3", "Missing " + " and ".join(x for x in ("ShortDescription", "Benefits") if blank(a.get(x))))
    add("1.3", "Catalog hygiene", "Actions missing ShortDescription or Benefits", len(miss), n_act, "%",
        "Lower is better", 0.10, 0.25, [a["_name"] for a in miss],
        "Fill descriptions; agents and NBA Advisor show them to customers.")

    # 1.4 single-action groups and inconsistent group naming
    grp = collections.Counter((a["_issue"], a["_group"]) for a in actions)
    singles = [f"{i}/{g}" for (i, g), c in grp.items() if c == 1]
    variants = sorted({g for (_, g) in grp if "_" in re.sub(r"^SME_", "", g, flags=re.I)})
    add("1.4", "Catalog hygiene", "Groups with a single action, or inconsistent group naming",
        len(singles) + len(variants), None, "count", "Lower is better", 0, 3,
        [f"Single: {s}" for s in singles] + [f"Naming (underscore style): {v}" for v in variants],
        "Consolidate tiny groups; adopt one naming convention.")

    # 2.1 no channel enabled
    noch = [a for a in actions if not a["_in"] and not a["_out"]]
    for a in noch:
        flag(a, "2.1", "")
    add("2.1", "Channel and treatment coverage", "Actions with no channel enabled", len(noch), None, "count",
        "Lower is better", 0, 1, [a["_name"] for a in noch], "Enable a channel or retire the action.")

    # 2.2 no treatment
    notr = [a for a in actions if not a["_trt"] and a["_name"] not in dups]
    for a in notr:
        flag(a, "2.2", "")
    add("2.2", "Channel and treatment coverage", "Actions with no treatment", len(notr), n_act, "%",
        "Lower is better", 0, 0.03, [a["_name"] for a in notr], "Create treatments or retire the action.")

    # 2.3 channel / treatment mismatch (actions that have treatments)
    mm = []
    for a in actions:
        if not a["_trt"] or a["_name"] in dups:
            continue
        cfg = set(a["_in"]) | set(a["_out"])
        gap, extra = cfg - a["_tch"], a["_tch"] - cfg
        if gap or extra:
            mm.append(a)
            d = []
            if gap:
                d.append("no treatment for " + ", ".join(sorted(gap)))
            if extra:
                d.append("treatment on disabled " + ", ".join(sorted(extra)))
            flag(a, "2.3", "; ".join(d))
    add("2.3", "Channel and treatment coverage",
        "Enabled channel with no treatment, or treatment on a channel that is not enabled",
        len(mm), n_act, "%", "Lower is better", 0.02, 0.10, [a["_name"] for a in mm],
        "Add the missing treatments or switch the channel off.")

    # 2.4 inactive actions / treatments
    ina = [a for a in actions if str(a.get("pyIsPropositionActive", "Always")) not in ("Always", "")]
    int_ = [t for t in treatments if str(t.get("pyIsActive", "true")).lower() == "false"]
    for a in ina:
        flag(a, "2.4", f"Action active = {a.get('pyIsPropositionActive')}")
    for t in int_:
        trt_flags[id(t)].append(("2.4", "Treatment inactive"))
    add("2.4", "Channel and treatment coverage", "Inactive actions or treatments still in the catalog",
        len(ina) + len(int_), n_act + n_trt, "%", "Lower is better", 0.02, 0.05,
        [a["_name"] for a in ina] + [f"{t.get('Treatment')} ({t.get('Channel ID')})" for t in int_],
        "Archive what is no longer used, or reactivate it.")

    # 3.1 visual treatments missing image / link
    vis = [t for t in treatments if t.get("Channel ID") in ("Web", "Mobile")]
    vbad = []
    for t in vis:
        miss_ = [f for f in ("ImageURL", "ClickThroughURL") if len(str(t.get(f) or "").strip()) < 8]
        if miss_:
            vbad.append(t)
            trt_flags[id(t)].append(("3.1", "Missing " + ", ".join(miss_)))
    add("3.1", "Content completeness", "Web and mobile treatments with no image or click-through URL",
        len(vbad), len(vis) or None, "%", "Lower is better", 0.05, 0.20,
        [t.get("Treatment", "") for t in vbad], "Load creative and landing links (or confirm a CMS supplies them).")

    # 3.2 messaging treatments without text
    msg_field = {"SMS": "pySMSMessage", "Push": "PushMessage", "Email": "pyEmailSubject"}
    msg = [t for t in treatments if t.get("Channel ID") in msg_field]
    mbad = []
    for t in msg:
        f = msg_field[t["Channel ID"]]
        if blank(t.get(f)) and blank(t.get("pyTemplateName")):
            mbad.append(t)
            trt_flags[id(t)].append(("3.2", f"{f} empty"))
    add("3.2", "Content completeness", "SMS or push without message text, email without subject",
        len(mbad), len(msg) or None, "%", "Lower is better", 0, 0.10,
        [f"{t.get('Treatment')} ({t.get('Channel ID')})" for t in mbad], "Write the message copy or link a template.")

    # 4.1 only global eligibility
    def levels(a):
        return {str(r["Type"]) for r in a["_policies"]}
    og = [a for a in actions if not any(t.startswith("Action ") for t in levels(a))]
    for a in og:
        flag(a, "4.1", "")
    add("4.1", "Eligibility and guardrails",
        "Actions relying only on global/group rules (no action-level policy)", len(og), n_act, "%",
        "Lower is better", 0.15, 0.35, [a["_name"] for a in og], "Add action-level eligibility and applicability.")

    # 4.2 sales actions without suitability
    sales = [a for a in actions if norm(a["_issue"]) in SALES_ISSUES]
    ns = [a for a in sales if "Action Suitability" not in levels(a)]
    for a in ns:
        flag(a, "4.2", "")
    add("4.2", "Eligibility and guardrails", "Sales actions with no suitability check", len(ns),
        len(sales) or None, "%", "Lower is better", 0.10, 0.30, [a["_name"] for a in ns],
        "Add suitability: vulnerability, compliance hold, affordability.")

    # 4.3 contradictory rules
    cond_re = re.compile(r"\(Customer\.([\w.]+)\)\s+is\s+(.+?)\s*$", re.I)
    contra = []
    for a in actions:
        facts = collections.defaultdict(set)
        for line in a["_conds"].split("\n"):
            m = cond_re.search(line.strip())
            if m:
                facts[m.group(1).split(".")[-1]].add(m.group(2).strip().lower())
        found = []
        for p, vals in facts.items():
            if "true" in vals and "false" in vals:
                found.append(f"{p} is both true and false")
            eq = {v for v in vals if v.startswith("equal to")}
            if len(eq) > 1:
                found.append(f"{p} equals {len(eq)} different values")
        for x, y in EXCLUSIVE_TRUE_PAIRS:
            if "true" in facts.get(x, ()) and "true" in facts.get(y, ()):
                found.append(f"{x} = true AND {y} = true (verify these can co-exist)")
        if found:
            contra.append(a)
            flag(a, "4.3", "; ".join(found))
            for f in found:
                policy_rows.append((a["_name"], "4.3", "Contradictory conditions", f))
    add("4.3", "Eligibility and guardrails", "Contradictory rules that may never be true together",
        len(contra), None, "count", "Lower is better", 0, 3, [a["_name"] for a in contra],
        "Fix or split the rules; run a simulation to confirm the action can be eligible.")

    # 4.4 property-name variants and exact-day triggers
    props = sorted({m for c in ep["Conditions"] for m in re.findall(r"\(Customer\.([\w.]+)\)", str(c))})
    leaf = {p: p.split(".")[-1] for p in props}
    variants44 = []
    pl = list(props)
    for i in range(len(pl)):
        for j in range(i + 1, len(pl)):
            a_, b_ = leaf[pl[i]].lower(), leaf[pl[j]].lower()
            if a_ != b_ and difflib.SequenceMatcher(None, a_, b_).ratio() >= 0.85 and not (
                    a_.startswith(b_) or b_.startswith(a_)) or (a_ != b_ and (a_.replace("ing", "") == b_.replace("ing", ""))):
                variants44.append(f"{leaf[pl[i]]} vs {leaf[pl[j]]}")
    exact = []
    for a in actions:
        for line in a["_conds"].split("\n"):
            if re.search(r"\((Customer\.[\w.]*(Day|Days)[\w.]*)\) is equal to \d+", line, re.I):
                exact.append(a["_name"])
                flag(a, "4.4", "Exact-day trigger: " + line.split(" - ", 1)[-1].strip())
                policy_rows.append((a["_name"], "4.4", "Exact-day trigger", line.split(" - ", 1)[-1].strip()))
    for v in variants44:
        users = [a["_name"] for a in actions if any(x in a["_conds"] for x in v.split(" vs "))]
        policy_rows.append((", ".join(users[:6]) + (" ..." if len(users) > 6 else ""), "4.4",
                            "Property name variants", v))
    add("4.4", "Eligibility and guardrails", "Same concept under different property names, or exact-day triggers",
        len(variants44) + len(set(exact)), None, "count", "Lower is better", 0, 2,
        [f"Names: {v}" for v in variants44] + [f"Exact day: {e}" for e in sorted(set(exact))],
        "Standardise property names; use day windows (between 25 and 30) instead of equals.")

    # 5.1 outbound without consent condition
    outb = [a for a in actions if set(a["_out"]) & OUTBOUND_CHANNELS]
    nc = [a for a in outb if not CONSENT_PATTERN.search(a["_conds"])]
    for a in nc:
        flag(a, "5.1", "channels " + ", ".join(a["_out"]))
    add("5.1", "Consent and contact fatigue", "Outbound actions with no consent condition", len(nc),
        len(outb) or None, "%", "Lower is better", 0, 0.10, [a["_name"] for a in nc],
        "Add consent checks per channel (or confirm channel-level policies enforce them).")

    # 5.2 contact policy coverage (higher is better)
    cp_names = set()
    if "Action" in cp:
        cp_names = {str(x).rstrip("/").split("/")[-1] for x in cp["Action"] if not blank(x)}
    covered = [a for a in actions if a["_name"] in cp_names]
    for a in actions:
        if a not in covered:
            flag(a, "5.2", "")
    add("5.2", "Consent and contact fatigue", "Actions covered by a contact (suppression) policy",
        len(covered), n_act, "%", "Higher is better", 0.80, 0.50, [a["_name"] for a in covered],
        "Add suppression rules (e.g. 2 ignores = pause 14 days) at group or action level.")

    # 6.1 adaptive learning off
    off = [a for a in actions if str(a.get("ApplyAnalytics", "true")).lower() == "false"]
    for a in off:
        flag(a, "6.1", "")
    add("6.1", "Arbitration and AI learning", "Actions with adaptive learning switched off", len(off), n_act, "%",
        "Lower is better", 0, 0.05, [a["_name"] for a in off], "Turn learning on unless there is a documented reason.")

    # 6.2 starting propensity out of range
    sp = []
    for a in actions:
        try:
            v = float(a.get("StartingPropensity", ""))
        except ValueError:
            continue
        if v <= 0 or v > 1:
            sp.append(a)
            flag(a, "6.2", f"StartingPropensity = {a.get('StartingPropensity')}")
    add("6.2", "Arbitration and AI learning", "Starting propensity outside 0-1, or 0", len(sp), None, "count",
        "Lower is better", 0, 2, [f"{a['_name']} ({a.get('StartingPropensity')})" for a in sp],
        "Set starting propensity between 0.01 and 1.")

    # 6.3 dominant value / weight overrides
    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None
    vals = [num(a.get("Value")) for a in actions if num(a.get("Value"))]
    med = statistics.median(vals) if vals else None
    dom = []
    for a in actions:
        v, w = num(a.get("Value")), num(a.get("Weight"))
        d = []
        if med and v and v > 100 * med:
            d.append(f"Value {v:g} vs median {med:g}")
        if w is not None and abs(w) >= 100:
            d.append(f"Weight {w:g}")
        if d:
            dom.append(a)
            flag(a, "6.3", "; ".join(d))
    add("6.3", "Arbitration and AI learning", "Value or weight overrides that dominate arbitration", len(dom),
        None, "count", "Lower is better", 0, 2, [a["_name"] for a in dom],
        "Use business levers and value within a sensible range; avoid +/-100 weights.")

    # 7.1 sales share
    add("7.1", "Strategic balance", "Share of actions under sales issues (Acquire)", len(sales), n_act, "%",
        "Lower is better", 0.45, 0.60, [f"{k}: {v}" for k, v in collections.Counter(a['_issue'] for a in actions).most_common()],
        "Add service, wellness and retention actions to balance the catalog.")

    return checks, act_flags, trt_flags, policy_rows


# --------------------------------------------------------------------------- #
# Workbook                                                                     #
# --------------------------------------------------------------------------- #
FONT = "Arial"
F = Font(name=FONT, size=10)
FB = Font(name=FONT, size=10, bold=True)
FH = Font(name=FONT, size=10, bold=True, color="FFFFFF")
FINPUT = Font(name=FONT, size=10, color="0000FF")
HFILL = PatternFill("solid", fgColor="1F3864")
INFILL = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
RAG = {"Green": "C6EFCE", "Amber": "FFEB9C", "Red": "FFC7CE"}
RAGF = {"Green": "006100", "Amber": "9C5700", "Red": "9C0006"}


def header(ws, row, cols, widths=None):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font, cell.fill, cell.border = FH, HFILL, BORDER
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def rag_format(ws, rng):
    for k in RAG:
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{k}"'],
                                      fill=PatternFill("solid", fgColor=RAG[k]), font=Font(name=FONT, color=RAGF[k], bold=True)))


def style_body(ws, r1, r2, c2, wrap_cols=()):
    for r in range(r1, r2 + 1):
        for c in range(1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            if cell.font is None or cell.font.name != FONT or cell.font == Font():
                cell.font = F
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=c in wrap_cols)


def build(path, out, actions, treatments, checks, act_flags, trt_flags, policy_rows, mode):
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    cr = wb.create_sheet("Check Results")
    af = wb.create_sheet("Action Findings")
    tf = wb.create_sheet("Treatment Findings")
    pf = wb.create_sheet("Policy Findings")

    # ---- Check Results
    cols = ["ID", "Dimension", "Check", "Affected", "Base", "Metric", "Unit", "Direction",
            "Green threshold", "Amber threshold", "Rating", "Score", "Examples", "How to fix"]
    header(cr, 1, cols, [6, 26, 48, 10, 8, 10, 7, 15, 11, 11, 10, 8, 70, 50])
    for i, c in enumerate(checks, 2):
        cr.cell(row=i, column=1, value=c["id"])
        cr.cell(row=i, column=2, value=c["dim"])
        cr.cell(row=i, column=3, value=c["title"])
        cr.cell(row=i, column=4, value=c["affected"])
        cr.cell(row=i, column=5, value=c["base"])
        cr.cell(row=i, column=6, value=f'=IF(G{i}="%",IF(N(E{i})=0,0,D{i}/E{i}),D{i})')
        cr.cell(row=i, column=7, value=c["unit"])
        cr.cell(row=i, column=8, value=c["direction"])
        for col, key in ((9, "green"), (10, "amber")):
            cell = cr.cell(row=i, column=col, value=c[key])
            cell.font, cell.fill = FINPUT, INFILL
        cr.cell(row=i, column=11, value=(
            f'=IF(H{i}="Higher is better",IF(F{i}>=I{i},"Green",IF(F{i}>=J{i},"Amber","Red")),'
            f'IF(F{i}<=I{i},"Green",IF(F{i}<=J{i},"Amber","Red")))'))
        cr.cell(row=i, column=12, value=f'=IF(K{i}="Green",100,IF(K{i}="Amber",50,0))')
        cr.cell(row=i, column=13, value=c["examples"])
        cr.cell(row=i, column=14, value=c["fix"])
        fmt = "0.0%" if c["unit"] == "%" else "0"
        for col in (6, 9, 10):
            cr.cell(row=i, column=col).number_format = fmt
    last = len(checks) + 1
    style_body(cr, 2, last, len(cols), wrap_cols=(3, 13, 14))
    for r in range(2, last + 1):
        for col in (9, 10):
            cr.cell(row=r, column=col).font, cr.cell(row=r, column=col).fill = FINPUT, INFILL
    rag_format(cr, f"K2:K{last}")
    note = cr.cell(row=last + 2, column=1,
                   value="Yellow cells with blue text are editable thresholds. Ratings, scores and the Summary update automatically.")
    note.font = Font(name=FONT, size=9, italic=True)

    # ---- Summary
    ws.column_dimensions["A"].width = 34
    for c, w in zip("BCDE", (12, 12, 14, 40)):
        ws.column_dimensions[c].width = w
    ws["A1"] = "CDH Health Check"
    ws["A1"].font = Font(name=FONT, size=16, bold=True, color="1F3864")
    meta = [("Catalog file", os.path.basename(path)),
            ("Run date", dt.date.today().isoformat()),
            ("Actions", len(actions)),
            ("Treatments", len(treatments)),
            ("Checks run", len(checks))]
    for r, (k, v) in enumerate(meta, 3):
        ws.cell(row=r, column=1, value=k).font = FB
        ws.cell(row=r, column=2, value=v).font = F
    ws["A9"], ws["B9"] = "Overall score (0-100)", None
    ws["A10"] = "Overall rating"
    ws["A9"].font = ws["A10"].font = Font(name=FONT, size=12, bold=True)
    hdr = 12
    for i, h in enumerate(["Dimension", "Weight", "Score", "Rating", "Main finding"], 1):
        cell = ws.cell(row=hdr, column=i, value=h)
        cell.font, cell.fill, cell.border = FH, HFILL, BORDER
    for k, (dim, wgt) in enumerate(DIMENSION_WEIGHTS):
        r = hdr + 1 + k
        ws.cell(row=r, column=1, value=dim)
        wc = ws.cell(row=r, column=2, value=wgt)
        wc.number_format, wc.font, wc.fill = "0%", FINPUT, INFILL
        ws.cell(row=r, column=3, value=f"=IFERROR(AVERAGEIF('Check Results'!$B$2:$B${last},A{r},'Check Results'!$L$2:$L${last}),0)").number_format = "0"
        ws.cell(row=r, column=4, value=f'=IF(C{r}>=75,"Green",IF(C{r}>=50,"Amber","Red"))')
        worst = sorted([c for c in checks if c["dim"] == dim], key=lambda c: -(c["affected"] or 0))
        ws.cell(row=r, column=5, value=(f"{worst[0]['title']}: {worst[0]['affected']}" if worst else ""))
    lr = hdr + len(DIMENSION_WEIGHTS)
    style_body(ws, hdr + 1, lr, 5, wrap_cols=(5,))
    for r in range(hdr + 1, lr + 1):
        ws.cell(row=r, column=2).font, ws.cell(row=r, column=2).fill = FINPUT, INFILL
    rag_format(ws, f"D{hdr+1}:D{lr}")
    ws["B9"] = f"=ROUND(SUMPRODUCT(B{hdr+1}:B{lr},C{hdr+1}:C{lr})/SUM(B{hdr+1}:B{lr}),0)"
    ws["B9"].number_format = "0"
    ws["B9"].font = Font(name=FONT, size=14, bold=True)
    ws["B10"] = '=IF(B9>=75,"Healthy",IF(B9>=50,"Needs attention","At risk"))'
    ws["B10"].font = Font(name=FONT, size=12, bold=True)
    ws.conditional_formatting.add("B10", FormulaRule(formula=['B9>=75'], fill=PatternFill("solid", fgColor=RAG["Green"])))
    ws.conditional_formatting.add("B10", FormulaRule(formula=['AND(B9>=50,B9<75)'], fill=PatternFill("solid", fgColor=RAG["Amber"])))
    ws.conditional_formatting.add("B10", FormulaRule(formula=['B9<50'], fill=PatternFill("solid", fgColor=RAG["Red"])))

    # issue mix
    mix_r = lr + 2
    ws.cell(row=mix_r, column=1, value="Actions by issue").font = FB
    mix = collections.Counter(a["_issue"] for a in actions)
    for i, (k, v) in enumerate(mix.most_common(), 1):
        ws.cell(row=mix_r + i, column=1, value=k).font = F
        ws.cell(row=mix_r + i, column=2, value=v).font = F
        pc = ws.cell(row=mix_r + i, column=3, value=f"=B{mix_r+i}/{len(actions)}")
        pc.number_format, pc.font = "0%", F
    notes_r = mix_r + len(mix) + 2
    defs_r = notes_r
    ws.cell(row=defs_r, column=1, value="Rating definitions").font = FB
    defs = [
        ("Level", "Rating", "Rule", "", "What it means"),
        ("Check", "Green", "Metric within the green threshold", "", "Healthy. No action needed."),
        ("Check", "Amber", "Past green but within the amber threshold", "", "Needs attention. Fix in the next release."),
        ("Check", "Red", "Past the amber threshold", "", "At risk. Fix before adding more actions or channels."),
        ("Dimension", "Green", "Score 75-100", "", "Healthy area."),
        ("Dimension", "Amber", "Score 50-74", "", "Some checks need attention."),
        ("Dimension", "Red", "Score below 50", "", "Most checks failing; priority area."),
        ("Overall", "Healthy", "Score 75-100", "", "Catalog is in good shape; focus on growth."),
        ("Overall", "Needs attention", "Score 50-74", "", "Targeted fixes needed."),
        ("Overall", "At risk", "Score below 50", "", "Remediation needed before scaling."),
    ]
    for i, row in enumerate(defs, 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=defs_r + i, column=j, value=v or None)
            c.border = BORDER
            if i == 1:
                c.font, c.fill = FH, HFILL
            else:
                c.font = F
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=defs_r + i, start_column=3, end_row=defs_r + i, end_column=4)
        if i > 1:
            k = {"Healthy": "Green", "Needs attention": "Amber", "At risk": "Red"}.get(row[1], row[1])
            rc = ws.cell(row=defs_r + i, column=2)
            rc.fill = PatternFill("solid", fgColor=RAG[k])
            rc.font = Font(name=FONT, size=10, bold=True, color=RAGF[k])
    notes_r = defs_r + len(defs) + 2
    notes = ["Notes",
             "Check scores: Green = 100, Amber = 50, Red = 0. A dimension's score is the average of its checks; the overall score is the weighted average of dimensions.",
             "Thresholds for each check are on the Check Results sheet; thresholds and weights (yellow cells) can be edited.",
             "Consent check only sees action, group and global rules in the export; confirm channel-level policies separately.",
             f"Policy-to-action mapping method: {mode}. Treatments are mapped to actions by name (exact, then fuzzy)."]
    for i, n in enumerate(notes):
        c = ws.cell(row=notes_r + i, column=1, value=n)
        c.font = FB if i == 0 else Font(name=FONT, size=9, italic=True)

    # ---- Action Findings
    ids = [c["id"] for c in checks if c["id"] != "7.1"]
    titles = {c["id"]: c["title"] for c in checks}
    titles["5.2"] = "Actions with no contact (suppression) policy"   # phrased as a finding
    acols = ["Issue", "Group", "Action", "Label", "Inbound", "Outbound", "Treatment channels", "# Treatments",
             "Policy levels", "# Findings"] + [titles[i] for i in ids] + ["Details"]
    header(af, 1, acols, [10, 20, 34, 30, 18, 18, 22, 11, 32, 10] + [18] * len(ids) + [100])
    af.row_dimensions[1].height = 80
    first_flag_col = 11
    for r, a in enumerate(actions, 2):
        fl = act_flags.get(a["_idx"], [])
        fids = {f[0] for f in fl}
        lv = sorted({("Global" if str(p["Type"]).startswith("All Issue") else
                      "Action" if str(p["Type"]).startswith("Action ") else "Group") for p in a["_policies"]})
        row = [a["_issue"], a["_group"], a["_name"], a.get("pyLabel", ""), ", ".join(a["_in"]), ", ".join(a["_out"]),
               ", ".join(sorted(a["_tch"])), len(a["_trt"]), ", ".join(lv), None]
        for j, v in enumerate(row, 1):
            af.cell(row=r, column=j, value=v)
        for j, cid in enumerate(ids):
            af.cell(row=r, column=first_flag_col + j, value="Yes" if cid in fids else "")
        lc = get_column_letter(first_flag_col + len(ids) - 1)
        af.cell(row=r, column=10, value=f'=COUNTIF({get_column_letter(first_flag_col)}{r}:{lc}{r},"Yes")')
        af.cell(row=r, column=first_flag_col + len(ids), value="\n".join(titles[c] + (f": {d}" if d else "") for c, d in fl))
    alast = len(actions) + 1
    style_body(af, 2, alast, len(acols), wrap_cols=(len(acols),))
    fl_rng = f"{get_column_letter(first_flag_col)}2:{get_column_letter(first_flag_col+len(ids)-1)}{alast}"
    af.conditional_formatting.add(fl_rng, CellIsRule(operator="equal", formula=['"Yes"'],
                                  fill=PatternFill("solid", fgColor=RAG["Red"])))
    for j, cid in enumerate(ids):
        af.cell(row=1, column=first_flag_col + j).comment = None
    af.auto_filter.ref = f"A1:{get_column_letter(len(acols))}{alast}"

    # ---- Treatment Findings
    tcols = ["Treatment", "Channel", "Mapped action", "Match", "Active", "Has image", "Has link", "Findings"]
    header(tf, 1, tcols, [40, 12, 34, 20, 8, 10, 10, 60])
    for r, t in enumerate(treatments, 2):
        fl = trt_flags.get(id(t), [])
        vals = [t.get("Treatment", ""), t.get("Channel ID", ""), t["_action"]["_name"] if t.get("_action") else "",
                t["_match"], t.get("pyIsActive", ""),
                "Yes" if len(str(t.get("ImageURL") or "").strip()) >= 8 else "No",
                "Yes" if len(str(t.get("ClickThroughURL") or "").strip()) >= 8 else "No",
                "\n".join(titles[c] + (f": {d}" if d else "") for c, d in fl)]
        for j, v in enumerate(vals, 1):
            tf.cell(row=r, column=j, value=v)
    tlast = len(treatments) + 1
    style_body(tf, 2, tlast, len(tcols), wrap_cols=(8,))
    tf.auto_filter.ref = f"A1:H{tlast}"

    # ---- Policy Findings
    pcols = ["Action(s)", "Check", "Finding", "Detail"]
    header(pf, 1, pcols, [50, 40, 26, 90])
    for r, row in enumerate(policy_rows, 2):
        row = (row[0], titles.get(row[1], row[1]), row[2], row[3])
        for j, v in enumerate(row, 1):
            pf.cell(row=r, column=j, value=v)
    style_body(pf, 2, max(2, len(policy_rows) + 1), 4, wrap_cols=(1, 2, 4))
    if not policy_rows:
        pf["A2"] = "No policy-level findings."

    try:
        from openpyxl.workbook.properties import CalcProperties
        wb.calculation = CalcProperties(fullCalcOnLoad=True)
    except Exception:
        pass
    wb.save(out)


def main():
    ap = argparse.ArgumentParser(description="Run the CDH Health Check on an Action Catalog export.")
    ap.add_argument("catalog", nargs="+", help="Action Catalog .xlsx, or the JSON dump zips / data.json files / a folder")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    src = a.catalog[0] if len(a.catalog) == 1 else "CatalogAction_JSON"
    if len(a.catalog) == 1 and not src.lower().endswith((".xlsx", ".xlsm", ".xls")):
        src = "CatalogAction_JSON"
    out = a.output or os.path.splitext(os.path.basename(src))[0] + "_HealthCheck.xlsx"
    actions, treatments, ep, cp, mode, closer = load(a.catalog)
    checks, af, tf, pr = run_checks(actions, treatments, ep, cp, closer)
    label = a.catalog[0] if src != "CatalogAction_JSON" else f"JSON dumps ({len(a.catalog)} input(s))"
    build(label, out, actions, treatments, checks, af, tf, pr, mode)
    print(f"Actions: {len(actions)}  Treatments: {len(treatments)}  Checks: {len(checks)}")
    for c in checks:
        print(f"  {c['id']:4} {c['affected']:>4}/{c['base'] if c['base'] else '-':<4} {c['title']}")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
