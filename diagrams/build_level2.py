# -*- coding: utf-8 -*-
"""Level 2 — the Oracle Worker black box from Level 1, opened up.

Every figure here comes from insurance-portal/backend/src/oracleWorker.js,
services/findings.js and the ai-service endpoints it calls.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramkit import (ACCENT, AI, BACKEND, CHAIN, EXTERNAL, HAIR, INK, MUTED,
                        NOTE, STORE, UI, WHITE, Canvas, save, text_width)

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1800, 1310

M = 90                 # page margin
CW = W - 2 * M         # content width  = 1620
COL = 510              # 3-column width
GAP = 45
X3 = [M, M + COL + GAP, M + 2 * (COL + GAP)]   # 90, 645, 1200
MID = W / 2


def endpoint_chip(c, x, y, path):
    c.chip(x, y, path, size=10.5, fill="#F3EFF8", stroke=AI[1], color=AI[1], mono=True)


def build():
    c = Canvas(W, H)
    c.text(M, 36, "HealthCVS — Level 2: Oracle Worker and the AI scoring engine", 26, "bold", INK)
    c.text(M, 72, "The one box in Level 1 that runs by itself. Everything below happens between "
                  "TX3 and TX4, with no human in the loop.", 14, "regular", MUTED)
    c.line([(M, 104), (W - M, 104)], color=HAIR, width=1.2, arrow=False)

    # ── 1 · trigger ────────────────────────────────────────────────────────
    c.band_label(M, 124, "1 · Trigger")
    triggers = [
        ("DoctorAuthenticated event", ["live ethers subscription", "fires the moment TX3 confirms"]),
        ("Startup catch-up scan", ["every claim still at on-chain status 1",
                                   "recovers events missed while offline"]),
        ("Run AI Oracle  (admin)", ["manual re-run from the claim page",
                                    "responds immediately, scores async"]),
    ]
    for i, (t, subs) in enumerate(triggers):
        c.titled_box(X3[i], 140, COL, 74, t, subs, fill=UI[0], stroke=UI[1],
                     title_size=13.5, body_size=11)
        c.line([(X3[i] + COL / 2, 214), (X3[i] + COL / 2, 236)], color=INK, width=1.6)

    c.box(M, 240, CW, 42, fill="#FDEEEF", stroke=ACCENT, width=1.6, r=8)
    c.text(MID, 251, "inFlight guard  —  all three routes reach the same pipeline, and a claim is "
                     "never scored twice", 12.5, "bold", ACCENT, "middle")
    c.line([(MID, 282), (MID, 306)], color=INK, width=1.7)

    # ── 2 · load ───────────────────────────────────────────────────────────
    c.band_label(M, 322, "2 · Load the claim")
    loads = [
        ("On-chain claim  ·  getClaim(id)", [
            "aadhaarHash · procedureCode · claimedAmount",
            "cidBill · cidPrescription · cidDischarge",
            "clerkAddress — who actually signed TX2"]),
        ("IPFS metadata bundle  ·  cidDischarge", [
            "all procedures with their ceilingAmount",
            "doctors · documents[] · hospital code",
            "insurance details · consent record"]),
        ("Mongo claim record", [
            "created, or every field refreshed from IPFS",
            "xaiCid and fraudScore nulled first, so a stale",
            "explanation cannot survive a chain reset"]),
    ]
    for i, (t, subs) in enumerate(loads):
        c.titled_box(X3[i], 338, COL, 100, t, subs, fill=WHITE, stroke=UI[1],
                     title_size=13, body_size=11)
    c.line([(MID, 438), (MID, 488)], color=INK, width=1.7)

    # ── 3 · evidence ───────────────────────────────────────────────────────
    c.band_label(M, 478, "3 · Gather evidence   ·   six independent sources, none of them decisive alone")
    EY, EH = 494, 396
    c.box(M - 12, EY, CW + 24, EH, fill="#FAFBFC", stroke=HAIR, width=1.4, r=12)

    row_a, row_b = EY + 16, EY + 208
    evidence = [
        (X3[0], row_a, "Document forensics", "/analyze-document", [
            "cidBill downloaded from IPFS to a temp file",
            "Tesseract OCR  →  ocr_text",
            "EfficientNetB3 300×300  →  tamper probability",
            "Grad-CAM heatmap when that probability > 0.50",
            "Gemini Flash gives an independent estimate and",
            "REPLACES the trained score whenever the key is set",
            "→  cvScore 0-100,  cvAvailable flag"]),
        (X3[1], row_a, "Bill reconciliation", "/predict/bill-check", [
            "is this a medical bill at all?  ≥ 3 medical terms",
            "parses the labelled total, patient name, dates",
            "claimed > billed × 1.10  →  overclaim_ratio",
            "a field it cannot read is reported as",
            "“not checked”, never as a discrepancy",
            "→  billed_total, discrepancies[], unchecked[]"]),
        (X3[2], row_a, "On-chain behaviour", "no AI call", [
            "getPatientClaims(hash)  →  claimsThisYear,",
            "daysSinceLastClaim",
            "scans every claim for the TX2 signer's",
            "hospitalRejectionRate",
            "same patient + procedure within 3 days  →",
            "duplicate episode  (shown, does not move the score)"]),
        (X3[0], row_b, "Structured fraud model", "/predict/tabular-fraud", [
            "7 features incl. amount_ceiling_ratio",
            "XGBoost probability × 100",
            "IsolationForest score_samples  →  anomaly %",
            "hybrid  =  0.70 · XGBoost  +  0.30 · anomaly",
            "SHAP sentences, carrying a synthetic-label caveat",
            "→  tabularScore 0-100"]),
        (X3[1], row_b, "Medical language", "/predict/nlp-validate", [
            "NIH ICD-10 description vs each OCR line,",
            "S-PubMedBERT cosine, match above 0.86",
            "NMC registration via Apify, cached 30 days",
            "doctor name token overlap ≥ 0.5",
            "ICD chapter ↔ department, ↔ procedure category",
            "→  nlpScore = clamp((0.90 − sim) / 0.15) × 100"]),
        (X3[2], row_b, "External and cross-claim", "/analyze-supporting-document", [
            "empanelment — TX2 signer must be a wallet",
            "registered to the hospital code on the claim",
            "consent contact reused across other policies",
            "treating doctor's record in past human reviews",
            "every supporting document OCR'd: slot match,",
            "Verhoeff Aadhaar → hash, PAN, policy no., diagnosis"]),
    ]
    for x, y, title, ep, subs in evidence:
        c.titled_box(x, y, COL, 180, title, subs, fill=WHITE, stroke=BACKEND[1],
                     title_size=13.5, body_size=10.5)
        endpoint_chip(c, x + 12, y + 152, ep)

    c.line([(MID, EY + EH), (MID, EY + EH + 26)], color=INK, width=1.7)

    # ── 4 · score ──────────────────────────────────────────────────────────
    c.band_label(M, 906, "4 · Turn evidence into one number")
    SY, SH = 922, 126
    c.titled_box(M, SY, 790, SH, "Weighted ensemble", [
        "finalScore  =  ( 0.50 · tabular  +  0.30 · cv  +  0.20 · nlp )  ÷  usedWeight",
        "usedWeight = 1.00 normally, 0.70 when the CV check did not run",
        "A model that could not run has its weight removed and the rest renormalised —",
        "a missing signal is never scored as a clean one."],
        fill=AI[0], stroke=AI[1], title_size=14, body_size=11)
    c.titled_box(M + 830, SY, 790, SH, "Findings accumulate", [
        "score  =  min( 100,  max( baseScore, maxFloor )  +  5 × (confirmed − 1) )",
        "14 finding types in the oracle, plus one per supporting document.",
        "Each carries a floor (75 / 60 / 0). “Could not verify” sets a floor but",
        "never escalates — an unreadable document is not evidence of fraud."],
        fill=AI[0], stroke=AI[1], title_size=14, body_size=11)
    c.line([(M + 395, SY + SH), (M + 395, SY + SH + 26)], color=INK, width=1.7, arrow=False)
    c.line([(M + 1225, SY + SH), (M + 1225, SY + SH + 26)], color=INK, width=1.7, arrow=False)
    c.line([(M + 395, SY + SH + 26), (M + 1225, SY + SH + 26)], color=INK, width=1.7, arrow=False)
    c.line([(MID, SY + SH + 26), (MID, SY + SH + 50)], color=INK, width=1.7)

    # ── 5 · commit ─────────────────────────────────────────────────────────
    c.band_label(M, 1114, "5 · Commit the result")
    OY = 1130
    outs = [
        ("XAI explanation  →  IPFS", STORE, [
            "component scores, weights, every finding,",
            "SHAP list, behavioural signals, Grad-CAM link",
            "→  xaiCid"]),
        ("Mongo claim record", STORE, [
            "fraudScore · xaiCid · scoreComponents",
            "firedSignals[] · unverifiedSignals[]",
            "status → ai_scored"]),
        ("TX4  updateFraudScore", CHAIN, [
            "signed by the oracle wallet",
            "written last, so Mongo can hold a score the",
            "chain does not yet have"]),
    ]
    for i, (t, pal, subs) in enumerate(outs):
        c.titled_box(X3[i], OY, COL, 92, t, subs, fill=pal[0], stroke=pal[1],
                     title_size=13, body_size=10.5)

    # ── failure note ───────────────────────────────────────────────────────
    c.box(M, OY + 106, CW, 40, fill=NOTE[0], stroke=NOTE[1], width=1.4, r=8)
    c.text(MID, OY + 116,
           "On failure: 3 attempts with 5s / 10s backoff, then status oracle_failed + oracleError, "
           "surfaced in the reviewer's panel.  A failed IPFS pin does not stop TX4.",
           11.5, "regular", INK, "middle")
    return c


if __name__ == "__main__":
    print(save(build(), "level2_oracle_ai", OUT))
