# -*- coding: utf-8 -*-
"""Level 0 — Context diagram. HealthCVS as a single black box."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramkit import (ACCENT, ACTOR, EXTERNAL, HAIR, INK, MUTED, WHITE,
                        Canvas, save, text_width)

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 950


def build():
    c = Canvas(W, H)

    c.text(78, 42, "HealthCVS — Level 0: Context", 26, "bold", INK)
    c.text(78, 78, "The whole system as one black box: who it serves, what crosses its boundary, "
                   "and which outside authorities it depends on.", 14, "regular", MUTED)
    c.line([(78, 108), (W - 78, 108)], color=HAIR, width=1.2, arrow=False)

    # ── the black box ──────────────────────────────────────────────────────
    bx, by, bw, bh = 550, 205, 500, 330
    c.box(bx, by, bw, bh, fill="#FBFCFD", stroke=INK, width=2.6, r=16)
    c.text(bx + bw / 2, by + 44, "HealthCVS", 40, "bold", INK, "middle")
    c.text(bx + bw / 2, by + 96, "Insurance Claim Verification System", 17, "regular", INK, "middle")
    c.line([(bx + 90, by + 132), (bx + bw - 90, by + 132)], color=HAIR, width=1.2, arrow=False)
    for i, ln in enumerate([
            "Verifies a health-insurance claim end to end,",
            "scores it for fraud with an explanation,",
            "and records every decision on a ledger",
            "no participant can rewrite."]):
        c.text(bx + bw / 2, by + 152 + i * 25, ln, 15, "regular", MUTED, "middle")
    c.chip(bx + bw / 2 - 118, by + bh - 52, "AI  ·  Blockchain  ·  Explainable decisions", 12)

    # ── actors ─────────────────────────────────────────────────────────────
    def actor(x, y, w, h, title, sub):
        c.box(x, y, w, h, fill=ACTOR[0], stroke=ACTOR[1], width=1.6, r=9)
        c.text(x + w / 2, y + 16, title, 15, "bold", INK, "middle")
        c.text(x + w / 2, y + 38, sub, 11.5, "regular", MUTED, "middle")

    AW, AH = 235, 66
    LX, RX = 78, W - 78 - AW

    c.band_label(LX, 170, "Supply the claim")
    left = [
        (218, "Hospital clerk", "opens the claim, uploads documents"),
        (306, "Treating doctor", "attests medical necessity"),
        (394, "Patient", "confirms with a one-time code"),
    ]
    for y, t, s in left:
        actor(LX, y, AW, AH, t, s)

    c.band_label(RX, 170, "Act on the result")
    right = [
        (218, "Insurance reviewer", "approves, reduces or rejects"),
        (306, "Finance officer", "records the settlement"),
        (394, "Auditor / regulator", "verifies the trail independently"),
    ]
    for y, t, s in right:
        actor(RX, y, AW, AH, t, s)

    # inbound flows
    inflow = [
        (218 + AH / 2, "claim + 5 documents"),
        (306 + AH / 2, "medical attestation"),
        (394 + AH / 2, "one-time consent code"),
    ]
    for y, label in inflow:
        c.line([(LX + AW, y), (bx - 4, y)], color=INK, width=1.8)
        c.edge_label((LX + AW + bx) / 2, y - 18, label)

    outflow = [
        (218 + AH / 2, "fraud score + reasons"),
        (306 + AH / 2, "approved amount"),
        (394 + AH / 2, "immutable audit trail"),
    ]
    for y, label in outflow:
        c.line([(bx + bw, y), (RX - 4, y)], color=INK, width=1.8)
        c.edge_label((bx + bw + RX) / 2, y - 18, label)

    # ── external services ──────────────────────────────────────────────────
    c.band_label(78, 606, "External services and infrastructure  ·  outside our control")
    ext = [
        ("NMC registry", "doctor registration\nvia Apify actor"),
        ("NIH ICD-10 API", "official diagnosis\ndescriptions"),
        ("Google Gemini Flash", "independent tamper\nestimate on a bill"),
        ("Pinata / IPFS", "content-addressed\ndocument storage"),
        ("Polygon Amoy / Ganache", "EVM chain the\ncontracts run on"),
    ]
    ew, eh, gap = 262, 92, 20
    ex0 = (W - (len(ext) * ew + (len(ext) - 1) * gap)) / 2
    ey, bus = 700, 660
    for i, (title, sub) in enumerate(ext):
        x = ex0 + i * (ew + gap)
        c.box(x, ey, ew, eh, fill=EXTERNAL[0], stroke=EXTERNAL[1], width=1.5, r=9, dash="5 4")
        c.text(x + ew / 2, ey + 15, title, 14, "bold", INK, "middle")
        for j, ln in enumerate(sub.split("\n")):
            c.text(x + ew / 2, ey + 40 + j * 18, ln, 11.5, "regular", MUTED, "middle")
        # riser from the shared bus down to this service
        cx = x + ew / 2
        c.line([(cx, bus), (cx, ey - 4)], color=MUTED, width=1.5, dash="5 4")
    # one bus, one arrow into the system box — keeps the five risers untangled
    c.line([(ex0 + ew / 2, bus), (ex0 + (len(ext) - 1) * (ew + gap) + ew / 2, bus)],
           color=MUTED, width=1.5, dash="5 4", arrow=False)
    c.line([(bx + bw / 2, bus), (bx + bw / 2, by + bh + 4)],
           color=MUTED, width=1.5, dash="5 4")
    c.edge_label(bx + bw / 2 + 112, bus - 26, "queries and responses", color=MUTED)

    c.text(W / 2, ey + eh + 30,
           "Everything HealthCVS itself is built from — two portals, the AI service, the oracle and "
           "four smart contracts — is inside the box and opened up in Level 1.",
           12.5, "italic", MUTED, "middle")

    # legend
    ly = H - 56
    c.line([(78, ly + 8), (128, ly + 8)], color=INK, width=1.8)
    c.text(138, ly, "data crossing the system boundary", 11.5, "regular", MUTED)
    c.line([(413, ly + 8), (463, ly + 8)], color=MUTED, width=1.5, dash="5 4", arrow=False)
    c.text(473, ly, "dependency on a third party", 11.5, "regular", MUTED)
    c.text(W - 78, ly, "Level 0 of 2  ·  HealthCVS  ·  Group C40", 11.5, "regular", MUTED, "end")
    return c


if __name__ == "__main__":
    print(save(build(), "level0_context", OUT))
