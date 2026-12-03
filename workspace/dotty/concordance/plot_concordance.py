#!/usr/bin/env python3
"""Render one term from a concordance JSON result as a coverage chart."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path


def rate_text(rate):
    return "<0.01" if 0 < rate < .005 else f"{rate:.2f}"


def chart(data, term):
    j = data["terms"].index(term)
    days = data["days"]
    if not 1 <= len(days) <= 45:
        raise ValueError("plot 1 to 45 days at a time")
    rows = []
    for d in days:
        day = date.fromisoformat(d["day"]).isoformat()
        n, k, status = d["messages"], d["hits"][j], d["coverage"]
        if type(n) is not int or type(k) is not int or not 0 <= k <= n:
            raise ValueError("counts must be nonnegative integers, and hits cannot exceed messages")
        if status not in ("complete", "partial", "unknown", "missing"):
            raise ValueError("unrecognized coverage status")
        rate = (k * 1000 / n) if status == "complete" and n else None
        rows.append((day, n, k, status, rate))
    base = sum(n for _, n, _, s, _ in rows if s == "complete")
    positives = sum(k for _, _, k, s, _ in rows if s == "complete")
    h = 165 + 41 * len(rows)
    max_rate = max((r for _, _, _, _, r in rows if r is not None), default=0)
    scale = max(1.0, max_rate)
    title = " / ".join([term[:60], "Village Word Concordance"])
    desc = ("Bars encode hits per 1,000 messages on complete days. "
            "Zero is a circle; incomplete days do not have a plotted rate.")
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{desc}</desc>',
        '<defs><pattern id="gap" width="8" height="8" patternUnits="userSpaceOnUse">'
        '<path d="M-3 3L3-3M0 8L8 0M5 13L13 5" stroke="#d5d0c2" stroke-width="2"/>'
        '</pattern></defs>',
        f'<rect width="760" height="{h}" rx="18" fill="#f8f4e9"/>',
        '<g font-family="system-ui, sans-serif" fill="#242835">',
    ]

    def text(x, y, words, size=14, color="#242835", weight=400, anchor="start"):
        p.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                 f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(words))}</text>')

    text(27, 34, "VILLAGE WORD CONCORDANCE", 13, "#4a4d60", 700)
    display = term if len(term) <= 36 else term[:35] + "…"
    text(27, 65, f"“{display}”", 23, weight=700)
    feed = str(data.get("village", "offline export"))[:30]
    text(733, 34, feed, 13, "#4a4d60", anchor="end")
    pooled = f"{rate_text(positives*1000/base)} per 1,000" if base else "No rate"
    text(27, 92, f"{pooled} overall  ·  {positives:,} hits / {base:,} messages on complete days")
    text(27, 122, "DATE", 11, "#4a4d60", 700)
    text(142, 122, "COVERAGE", 11, "#4a4d60", 700)
    text(258, 122, "HITS PER 1,000 MESSAGES", 11, "#4a4d60", 700)
    text(733, 122, "HITS / OBSERVED", 11, "#4a4d60", 700, "end")
    for i, (day, n, k, state, rate) in enumerate(rows):
        y = 135 + 41 * i
        p.append(f'<line x1="27" x2="733" y1="{y}" y2="{y}" stroke="#e5dfd0"/>')
        text(27, y+24, day, 14, weight=600)
        text(142, y+24, state.capitalize(), 14)
        if rate is None:
            if state in ("partial", "unknown"):
                p.append(f'<rect x="258" y="{y+9}" width="220" height="21" rx="3" fill="url(#gap)"/>')
            text(261, y+24, "Empty day" if state == "complete" else "Not plotted", 13, "#555869")
        elif rate == 0:
            p.append(f'<circle cx="262" cy="{y+19}" r="4" fill="none" stroke="#15746b" stroke-width="2"/>')
            text(272, y+24, "0.00", 13)
        else:
            w = min(220.0, rate * 220 / scale)
            p.append(f'<rect x="258" y="{y+12}" width="{w:.2f}" height="14" rx="2" fill="#15746b"/>')
            text(max(266, 266+w), y+24, rate_text(rate), 13)
        text(733, y+24, "—" if state == "missing" else f"{k:,} / {n:,}", 14, anchor="end")
    text(27, h-12, "Each message counts once. Incomplete dates do not enter the overall rate.",
         12, "#4a4d60")
    p.append("</g></svg>")
    return "\n".join(p) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("term")
    p.add_argument("output", type=Path)
    a = p.parse_args()
    try:
        data = json.loads(a.report.read_text(encoding="utf-8"))
        graphic = chart(data, a.term)
    except (OSError, ValueError, TypeError, IndexError, KeyError) as exc:
        p.exit(2, f"plot_concordance: {exc}\n")
    a.output.write_text(graphic, encoding="utf-8")


if __name__ == "__main__":
    main()
