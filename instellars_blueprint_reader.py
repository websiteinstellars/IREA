"""Read a Pega GenAI Blueprint PDF (Customer Engagement) into a JSON file.

Used by Instellars_CDH_Blueprint_PROMPT.md. It only reads the PDF and writes one file. It doesn't connect to anything.

    python -m pip install pdfplumber
    python instellars_blueprint_reader.py <blueprint.pdf> <output.json>

The kind of each text is recognised by its size, colour and position. If Pega changes the PDF's design, the counts at
the end will be wrong or the script will say what it missed. Compare them with the PDF before you use the file.
"""
import json
import logging
import re
import sys
from collections import Counter

import pdfplumber

logging.getLogger("pdfminer").setLevel(logging.ERROR)

BLUE, TEAL, ORG, NAVY, WHITE = (.24, .40, .73), (.29, .64, .65), (.29, .56, .89), (0, .12, .37), (1, 1, 1)


def near(a, b):
    return a is not None and len(a) == len(b) and all(abs(x - y) < .04 for x, y in zip(a, b))


def segments(page):
    """Text lines, split where there is a wide gap, so that neighbouring cards stay apart."""
    out = []
    for w in page.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], x_tolerance=1.5, keep_blank_chars=False):
        col = tuple(w["non_stroking_color"] or ())
        s = out[-1] if out else None
        if s and abs(s["top"] - w["top"]) < 2 and -1 < w["x0"] - s["x1"] < 9 and near(s["col"], col) \
                and abs(s["size"] - w["size"]) < .2:
            s["text"] += " " + w["text"]
            s["x1"] = w["x1"]
        else:
            out.append(dict(text=w["text"], x0=w["x0"], x1=w["x1"], top=w["top"], size=w["size"], col=col,
                            font=w["fontname"], page=page.page_number))
    # Put the value in the grey box next to its label
    for label in [s for s in out if s["x0"] < 40 and s["text"] in ("Product", "Objective", "Channel")]:
        box = [s for s in out if s is not label and abs(s["top"] - label["top"]) < 8 and label["x1"] < s["x0"] < 260]
        if box:
            label["text"] += " " + " ".join(b["text"] for b in sorted(box, key=lambda b: b["x0"]))
            out = [s for s in out if not any(s is b for b in box)]
    return sorted(out, key=lambda s: (round(s["top"]), s["x0"]))


def join(a, b):
    if not a:
        return b
    return a + b if a.endswith("-") else a + " " + b


def squash(t):
    return re.sub(r"\W", "", t).lower()


def is_remnant(cut, whole):
    """A line cut off at the foot of a page is printed again in full on the next page."""
    it = iter(squash(whole))
    return len(squash(cut)) > 2 and all(c in it for c in squash(cut))


def main(pdf_path, out_path):
    sys.stdout.reconfigure(encoding="utf8")
    warnings, missed = [], []
    with pdfplumber.open(pdf_path) as pdf:
        pages = [segments(p) for p in pdf.pages]

    segs = []
    for i, page in enumerate(pages):
        for s in page:
            following = pages[i + 1][:4] if i + 1 < len(pages) else []
            line = [o for o in page if abs(o["top"] - s["top"]) < 2 and near(o["col"], s["col"])]
            if s["top"] > 740 and any(is_remnant("".join(o["text"] for o in line), n["text"])
                                      and abs(n["x0"] - line[0]["x0"]) < 30
                                      and near(n["col"], s["col"]) for n in following):
                continue
            segs.append(s)

    # Split the document into its big sections
    sections, name = {"Cover": []}, "Cover"
    for s in segs:
        if 15 < s["size"] < 17 and near(s["col"], NAVY):
            name = s["text"]
            sections[name] = []
        else:
            sections[name].append(s)

    cover = sections["Cover"]
    title = cover[0]["text"] if cover else ""
    ref = next((re.search(r"CDHBP-\d+", s["text"]).group() for s in cover if re.search(r"CDHBP-\d+", s["text"])), None)
    context = " ".join(s["text"] for s in sections.get("Customer Engagement Strategy Context", []))
    context = re.sub(r"^Objective\s+|\s*Organization name.*$", "", context)

    # Actions and treatments
    actions, act, msg = [], None, None
    for s in sections.get("Customer Actions and Treatments", []):
        t, x, z = s["text"], s["x0"], s["size"]
        if near(s["col"], BLUE) and 12 < z < 14:
            if t != "Messages":
                act = dict(name=t, description="", product=None, objective=None, page=s["page"], treatments=[])
                actions.append(act)
                msg = None
        elif act is None:
            missed.append(s)
        elif x < 12 and t.split()[0] in ("Product", "Objective") and 9.5 < z < 10.7:
            key, _, val = t.partition(" ")
            act[key.lower()] = val or None
        elif x < 12 and 10.7 < z < 12:
            act["description"] = join(act["description"], t)
        elif 12 <= x < 40 and 12 < z < 14:
            msg = dict(name=t, channel=None, page=s["page"])
            act["treatments"].append(msg)
        elif msg is None:
            missed.append(s)
        elif 12 <= x < 40 and t.startswith("Channel"):
            msg["channel"] = t.partition(" ")[2] or None
        elif near(s["col"], TEAL):
            m = last_with(act, actions, "Mobile", "headline") or msg
            m["headline"] = join(m.get("headline", ""), t)
        elif near(s["col"], ORG):
            msg["_sender"] = join(msg.get("_sender", ""), t)
        elif x > 190 and 9.4 < z < 10:
            m = msg if "headline" in msg else (last_with(act, actions, "Mobile", "button") or msg)
            m["body"] = join(m.get("body", ""), t)
        elif x > 190 and 10.7 < z < 12:
            m = msg if "headline" in msg else (last_with(act, actions, "Mobile", "button") or msg)
            m["button"] = join(m.get("button", ""), t)
        elif x > 190 and 8.5 < z < 9.4:
            msg["message"] = join(msg.get("message", ""), t)
        else:
            missed.append(s)

    # Journeys
    journeys, j, row = [], None, []
    for s in sections.get("Customer Journeys", []):
        t, x, z = s["text"], s["x0"], s["size"]
        if "ExtraBold" in s["font"] and x < 12:
            j = dict(name=t, product=None, objective=None, description="", page=s["page"], stages=[])
            journeys.append(j)
            row, j["_top"] = [], s["top"]
        elif j is None:
            missed.append(s)
        elif not j["stages"] and x > 300 and abs(s["top"] - j["_top"]) < 8:
            j["objective" if j["product"] else "product"] = t
        elif near(s["col"], WHITE):
            if row and abs(row[0]["_top"] - s["top"]) > 5 or (row and row[0]["_page"] != s["page"]):
                row = []
            st = dict(name=t, trigger=None, actions=[], _x=(x + s["x1"]) / 2, _top=s["top"], _page=s["page"])
            row.append(st)
            j["stages"].append(st)
        elif "Italic" in s["font"] and row:
            st = min(row, key=lambda r: abs(r["_x"] - (x + s["x1"]) / 2))
            st["trigger"] = join(st["trigger"] or "", t)
        elif near(s["col"], BLUE) and row:
            st = min(row, key=lambda r: abs(r["_x"] - 25 - x))
            prev = st.get("_last")
            if prev and prev["page"] == s["page"] and 0 < s["top"] - prev["top"] < 16:
                st["actions"][-1] = join(st["actions"][-1], t)
            else:
                st["actions"].append(t)
            st["_last"] = s
        elif x < 12 and 10.7 < z < 12:
            j["description"] = join(j["description"], t)
        else:
            missed.append(s)

    # Plain sections: headings with text below them
    def blocks(section):
        res = []
        for s in sections.get(section, []):
            if 12 < s["size"] < 14:
                res.append(dict(name=s["text"], text=""))
            elif res:
                res[-1]["text"] = join(res[-1]["text"], s["text"])
        return res

    setup = {b["name"]: [v.strip() for v in b["text"].split(",")] for b in blocks("Setup")}

    # Checks
    by = {squash(a["name"]): a for a in actions}
    used = Counter()
    for j in journeys:
        for st in j["stages"]:
            for n in st["actions"]:
                used[squash(n)] += 1
                if squash(n) not in by:
                    warnings.append(f"Journey '{j['name']}', stage '{st['name']}': '{n}' is not in the list of actions")
            st["actions"] = [by[squash(n)]["name"] if squash(n) in by else n for n in st["actions"]]
            if not st["actions"]:
                warnings.append(f"Journey '{j['name']}': stage '{st['name']}' has no actions")
    for n, c in Counter(squash(a["name"]) for a in actions).items():
        if c > 1:
            warnings.append(f"{c} actions have the name '{by[n]['name']}'")
    names = Counter((t["channel"], squash(t["name"])) for a in actions for t in a["treatments"])
    for a in actions:
        a["inJourney"] = bool(used[squash(a["name"])])
        for k in ("product", "objective", "description"):
            if not a[k]:
                warnings.append(f"Action '{a['name']}' (page {a['page']}): no {k}")
        if a["description"].rstrip().endswith("…"):
            warnings.append(f"Action '{a['name']}' (page {a['page']}): the description is cut off in the PDF")
        if not a["treatments"]:
            warnings.append(f"Action '{a['name']}' (page {a['page']}): no messages")
        for t in a["treatments"]:
            where = f"Action '{a['name']}', message '{t['name']}' (page {t['page']})"
            if not t["channel"]:
                warnings.append(f"{where}: no channel")
            need = ("headline", "body", "button") if t["channel"] == "Mobile" else ("message",) if t["channel"] == "Push" else ()
            for k in need:
                if not t.get(k):
                    warnings.append(f"{where}: no {k}")
            if names[(t["channel"], squash(t["name"]))] > 1:
                warnings.append(f"{where}: another {t['channel']} message has the same name")
    for s in missed:
        warnings.append(f"Not placed, page {s['page']}: {s['text'][:80]}")

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
        return [clean(v) for v in o] if isinstance(o, list) else o

    counts = dict(pages=len(pages), journeys=len(journeys), stages=sum(len(j["stages"]) for j in journeys),
                  actions=len(actions), actionsInJourneys=sum(a["inJourney"] for a in actions),
                  treatments=dict(Counter(str(t["channel"]) for a in actions for t in a["treatments"])),
                  perProductAndObjective={f"{o} / {p}": c for (o, p), c in
                                          sorted(Counter((str(a["objective"]), str(a["product"])) for a in actions).items())})
    data = dict(title=title, reference=ref, context=context, setup=setup, counts=counts, warnings=warnings,
                journeys=journeys, actions=actions, personas=blocks("Customer Personas"),
                brandVoice=blocks("Brand Voice"), data=blocks("Data"))
    with open(out_path, "w", encoding="utf8", newline="\n") as f:
        json.dump(clean(data), f, ensure_ascii=False, indent=2)
    print(json.dumps(counts, ensure_ascii=False, indent=2))
    print(len(warnings), "warnings")
    for w in warnings:
        print("-", w)


def last_with(act, actions, channel, key):
    """The most recent message in this channel that still misses a text: a phone picture can run on to the next page."""
    for t in reversed(act["treatments"]):
        if t["channel"] == channel and key not in t:
            return t
    return None


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
