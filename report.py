"""Turns evaluation results into text for the terminal or a web page."""
import json
from html import escape

STYLE = """
body { margin: 0 auto; max-width: 960px; padding: 24px 16px; font: 16px/1.5 system-ui, sans-serif; color: #1f2937; }
h1 { margin: 0; } .scroll { overflow-x: auto; } table { width: 100%; border-collapse: collapse; margin: 16px 0; }
th, td { padding: 8px 12px; text-align: left; border-bottom: 1px solid #d1d5db; vertical-align: top; }
td.number, th.number { text-align: right; font-variant-numeric: tabular-nums; } code { overflow-wrap: anywhere; }
.pass { color: #166534; } .fail, .error, .timeout { color: #b91c1c; } summary { cursor: pointer; padding: 8px 0; }
"""


def to_text(problem, reports):
    lines = [problem["title"]]
    for r in reports:
        lines.append(f"{r['score']:>4}/100  {r['submission']}  ({r['passed']} of {r['total']} cases)")
        for c in r["cases"]:
            if c["status"] != "pass":
                lines.append(f"          {c['status'].upper()}  {c['name']}{explain(c)}")
    return "\n".join(lines)


def explain(case):
    if case["status"] == "fail":
        return f": expected {short(case['expected'])}, got {short(case['output'])}"
    return f": {case['output']}" if case["status"] != "pass" and case["output"] else ""


def short(value):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 120 else text[:117] + "..."


def to_html(problem, reports):
    ranking = "".join(
        f"<tr><td>{escape(r['submission'])}</td><td class=number>{r['score']}</td>"
        f"<td class=number>{r['passed']} of {r['total']}</td><td class=number>{r['ms']}</td></tr>"
        for r in reports)
    details = "".join(
        f"<details><summary>{escape(r['submission'])}: {r['score']}/100</summary><div class=scroll><table>"
        "<tr><th>Case<th>Result<th>Details</tr>"
        + "".join(f"<tr><td>{escape(c['name'])}</td><td class={c['status']}>{c['status']}</td>"
                  f"<td><code>{escape(explain(c).removeprefix(': '))}</code></td></tr>" for c in r["cases"])
        + "</table></div></details>" for r in reports)
    title = escape(problem["title"])
    return (f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'>"
            f"<title>{title}</title><style>{STYLE}</style><h1>{title}</h1><p>{len(reports)} submissions</p>"
            "<div class=scroll><table><tr><th>Submission<th class=number>Score<th class=number>Cases passed"
            f"<th class=number>Time (ms)</tr>{ranking}</table></div><h2>Details</h2>{details}</html>")
