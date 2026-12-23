# -*- coding: utf-8 -*-
"""Level 1 — the Level 0 black box opened into its subsystems.

Layout note: every vertical run uses a reserved corridor between boxes
(450-500, 730-800, 1090-1130) so no connector crosses a filled shape.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramkit import (ACCENT, AI, BACKEND, CHAIN, EXTERNAL, HAIR, INK, MUTED,
                        STORE, UI, WHITE, Canvas, save)

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1760, 960

GUT = 60                      # band-label gutter
C1, C1W = 150, 410            # hospital column
C2, C2W = 680, 410            # insurance column
AIX, AIW = 1150, 240          # AI service column
EXX, EXW = 1432, 256          # external column

# reserved vertical corridors
K_LEFT, K_MID_A, K_MID_B, K_RIGHT = 475, 750, 780, 1112


def build():
    c = Canvas(W, H)
    c.text(GUT, 36, "HealthCVS — Level 1: Subsystems", 26, "bold", INK)
    c.text(GUT, 72, "The black box opened up. TX numbers are the seven claim transactions — "
                    "of these, only TX4 is fired automatically.", 14, "regular", MUTED)
    c.line([(GUT, 104), (W - GUT, 104)], color=HAIR, width=1.2, arrow=False)

    # ── presentation ───────────────────────────────────────────────────────
    c.band_label(GUT, 132, "Presentation")
    c.titled_box(C1, 126, C1W, 84, "Hospital Portal  ·  React 18 + Vite",
                 ["5-step claim wizard · patient records · claim tracking",
                  "JWT in localStorage (hcvs_token)   ·   :5173"],
                 fill=UI[0], stroke=UI[1], title_size=14, body_size=11.5)
    c.titled_box(C2, 126, C2W, 84, "Insurance Portal  ·  React 18 + Vite",
                 ["claim review · XAI panel · enrolment · empanelment",
                  "JWT in localStorage (hcvs_ins_token)   ·   :5174"],
                 fill=UI[0], stroke=UI[1], title_size=14, body_size=11.5)

    # ── application ────────────────────────────────────────────────────────
    c.band_label(GUT, 252, "Application")
    c.titled_box(C1, 246, C1W, 172, "Hospital Backend  ·  Express  :5000",
                 ["routes  claims · patients · documents · consent",
                  "             doctors · procedures · staff · insurance",
                  "services  blockchain · pinata · otp · aadhaar", "",
                  "signs as HOSPITAL_CLERK_ROLE + DOCTOR_ROLE"],
                 fill=BACKEND[0], stroke=BACKEND[1], title_size=14, body_size=11.5)
    c.titled_box(C2, 246, C2W, 172, "Insurance Backend  ·  Express  :5001",
                 ["routes  claims · patients · policy · hospitals · staff",
                  "services  blockchain · empanelment · findings",
                  "             patientSignals · supportingDocs · aadhaar", "",
                  "signs as INSURER_ROLE  ·  holds the ORACLE key"],
                 fill=BACKEND[0], stroke=BACKEND[1], title_size=14, body_size=11.5)

    # the Level 2 black box — in-process inside the insurance backend
    ox, oy, ow, oh = C2 + 14, 436, 306, 76
    c.box(ox, oy, ow, oh, fill="#FDEEEF", stroke=ACCENT, width=2.4, r=10, dash="7 5")
    c.text(ox + ow / 2, oy + 11, "Oracle Worker", 16, "bold", ACCENT, "middle")
    c.text(ox + ow / 2, oy + 34, "in-process, not a separate service", 11, "regular", MUTED, "middle")
    c.text(ox + ow / 2, oy + 53, "expanded in Level 2", 11.5, "bold", ACCENT, "middle")
    c.line([(ox + ow / 2, 418), (ox + ow / 2, oy - 4)], color=ACCENT, width=1.7)

    # AI service
    c.titled_box(AIX, 246, AIW, 274, "AI Service",
                 ["FastAPI + uvicorn  ·  :8000", "",
                  "/analyze-document",
                  "/analyze-supporting-document",
                  "/predict/tabular-fraud",
                  "/predict/nlp-validate",
                  "/predict/bill-check",
                  "/verify-doctor", "",
                  "EfficientNetB3 + Grad-CAM",
                  "XGBoost + IsolationForest + SHAP",
                  "S-PubMedBERT  ·  Tesseract OCR"],
                 fill=AI[0], stroke=AI[1], title_size=15, body_size=11)

    # ── data stores ────────────────────────────────────────────────────────
    c.band_label(GUT, 550, "Data stores")
    c.titled_box(C1, 544, 300, 104, "MongoDB  ·  hospital",
                 ["patients · doctors · procedures",
                  "claimconsents (OTP) · users"],
                 fill=STORE[0], stroke=STORE[1], title_size=13.5, body_size=11)
    c.titled_box(500, 544, 230, 104, "IPFS  ·  Pinata",
                 ["claim documents", "metadata bundle", "XAI explanation JSON"],
                 fill=STORE[0], stroke=STORE[1], title_size=13.5, body_size=11)
    c.titled_box(800, 544, 290, 104, "MongoDB  ·  insurer",
                 ["claims — scores, findings, reviews",
                  "enrolledpatients · empanelledhospitals"],
                 fill=STORE[0], stroke=STORE[1], title_size=13.5, body_size=11)

    # ── ledger ─────────────────────────────────────────────────────────────
    c.band_label(GUT, 694, "Ledger")
    lx, ly_, lw, lh = 150, 688, 1220, 168
    c.box(lx, ly_, lw, lh, fill=CHAIN[0], stroke=CHAIN[1], width=1.8, r=12)
    c.text(lx + 20, ly_ + 12, "Ganache (local)   /   Polygon Amoy   ·   Solidity 0.8.20 + OpenZeppelin",
           13, "bold", CHAIN[1])
    contracts = [
        ("RoleManager", ["OpenZeppelin AccessControl", "admin · insurer · clerk · doctor"]),
        ("PatientRegistry", ["TX1", "aadhaarHash → policy, wallet"]),
        ("ClaimSubmission", ["TX2 · TX3 · TX4", "claim struct + 8 statuses"]),
        ("AutoAdjudication", ["TX5 · TX6 · TX7", "PM-JAY ceilings, partial settle"]),
    ]
    for i, (t, subs) in enumerate(contracts):
        x = lx + 20 + i * 300
        c.box(x, ly_ + 46, 280, 100, fill=WHITE, stroke=CHAIN[1], width=1.4, r=8)
        c.text(x + 140, ly_ + 60, t, 13.5, "bold", INK, "middle")
        for j, s in enumerate(subs):
            c.text(x + 140, ly_ + 86 + j * 18, s, 11, "regular", MUTED, "middle")

    # ── external ───────────────────────────────────────────────────────────
    c.band_label(EXX, 132, "External")
    for i, (t, s) in enumerate([("NMC registry", "via Apify actor"),
                                ("NIH ICD-10 API", "diagnosis descriptions"),
                                ("Google Gemini Flash", "tamper estimate")]):
        y = 254 + i * 84
        c.box(EXX, y, EXW, 64, fill=EXTERNAL[0], stroke=EXTERNAL[1], width=1.4, r=8, dash="5 4")
        c.text(EXX + EXW / 2, y + 13, t, 12.5, "bold", INK, "middle")
        c.text(EXX + EXW / 2, y + 35, s, 11, "regular", MUTED, "middle")
        c.line([(AIX + AIW, y + 32), (EXX - 4, y + 32)], color=MUTED, width=1.4, dash="5 4")

    # ── flows ──────────────────────────────────────────────────────────────
    A = dict(color=INK, width=1.7)

    # UI → backend
    for cx in (C1 + C1W / 2, C2 + C2W / 2):
        c.line([(cx, 210), (cx, 242)], **A)
        c.edge_label(cx + 86, 218, "REST + JWT")

    # backend ↔ backend (server to server)
    c.line([(C1 + C1W, 300), (C2 - 4, 300)], color=BACKEND[1], width=1.7, back_arrow=True)
    c.edge_label((C1 + C1W + C2) / 2, 272, "x-api-key", color=BACKEND[1])
    c.edge_label((C1 + C1W + C2) / 2, 316, "policy · notes", color=MUTED)

    # backends → their own stores
    c.line([(250, 418), (250, 540)], **A)
    c.line([(1045, 418), (1045, 540)], **A)

    # hospital backend → IPFS   (corridor: inside both boxes at x=530)
    c.line([(530, 418), (530, 540)], **A)
    c.edge_label(530, 466, "upload documents")

    # oracle → IPFS  (fetch claim documents, pin the XAI JSON)
    c.line([(710, 512), (710, 540)], color=MUTED, width=1.6, back_arrow=True)
    c.edge_label(668, 522, "fetch  ·  pin XAI", color=MUTED)

    # hospital backend → chain (TX2, TX3)  — corridor 450-500
    c.line([(K_LEFT, 418), (K_LEFT, 684)], color=ACCENT, width=1.8)
    c.edge_label(K_LEFT, 656, "TX2  ·  TX3", color=ACCENT)

    # oracle ↔ chain (TX4 out, DoctorAuthenticated in) — corridor 730-800
    c.line([(K_MID_A, 512), (K_MID_A, 684)], color=ACCENT, width=1.8)
    c.line([(K_MID_B, 684), (K_MID_B, 516)], color=ACCENT, width=1.8)
    c.edge_label(765, 656, "TX4 score   ·   DoctorAuthenticated event", color=ACCENT)

    # insurance backend → chain (TX1, TX5-7) — corridor 1090-1130
    c.line([(C2 + C2W, 380), (K_RIGHT, 380), (K_RIGHT, 684)], color=ACCENT, width=1.8)
    c.edge_label(K_RIGHT, 656, "TX1  ·  TX5  ·  TX6  ·  TX7", color=ACCENT)

    # oracle → AI service
    c.line([(ox + ow, oy + oh / 2), (AIX - 4, oy + oh / 2)], color=AI[1], width=1.7)
    c.edge_label(1042, oy + oh / 2 - 24, "HTTP  ·  5 endpoints", color=AI[1])

    # ── legend ─────────────────────────────────────────────────────────────
    lgy = H - 52
    x = GUT
    for col, dash, label in [(INK, None, "application call"),
                             (ACCENT, None, "on-chain transaction / event"),
                             (AI[1], None, "AI service call"),
                             (MUTED, "5 4", "third-party dependency")]:
        c.line([(x, lgy + 8), (x + 44, lgy + 8)], color=col, width=1.7,
               dash=dash, arrow=not dash)
        c.text(x + 54, lgy, label, 11.5, "regular", MUTED)
        x += 54 + len(label) * 6.4 + 52
    c.text(W - GUT, lgy, "Level 1 of 2  ·  HealthCVS  ·  Group C40", 11.5, "regular", MUTED, "end")
    return c


if __name__ == "__main__":
    print(save(build(), "level1_subsystems", OUT))
