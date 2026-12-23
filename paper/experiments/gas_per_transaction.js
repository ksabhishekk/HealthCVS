// Table V (gas). Run from the repository root:  npx hardhat run paper/experiments/gas_per_transaction.js
// Gas per lifecycle transaction on the in-process Hardhat network (solc 0.8.20, optimizer 200 runs).
const { ethers } = require("hardhat");
const path = require("path");
const { procedures: RATES } = require(path.join(process.cwd(), "config/procedure_rates.json"));
const hashOf = (a) => ethers.keccak256(ethers.toUtf8Bytes(a));
const keyOf = (p) => ethers.keccak256(ethers.toUtf8Bytes(p));
const out = {};
const gas = async (label, txp) => { const r = await (await txp).wait(); (out[label] ||= []).push(Number(r.gasUsed)); return r; };
const dep = async (name, ...args) => {
  const c = await (await ethers.getContractFactory(name)).deploy(...args);
  const r = await c.deploymentTransaction().wait();
  out["deploy " + name] = [Number(r.gasUsed)];
  return c;
};
async function main() {
  const [admin, insurer, clerk, doctor] = await ethers.getSigners();
  const rm = await dep("RoleManager");
  const reg = await dep("PatientRegistry", await rm.getAddress());
  const cl = await dep("ClaimSubmission", await rm.getAddress(), await reg.getAddress());
  const adj = await dep("AutoAdjudication", await rm.getAddress(), await cl.getAddress(), await reg.getAddress());
  await reg.setAdjudicator(await adj.getAddress());
  await cl.setAdjudicator(await adj.getAddress());
  await gas("setProcedureRates (15 codes)", adj.setProcedureRates(RATES.map(r => r.code), RATES.map(r => r.rate)));
  await rm.grantInsurer(insurer.address); await rm.grantHospitalClerk(clerk.address); await rm.grantDoctor(doctor.address);
  const now = (await ethers.provider.getBlock("latest")).timestamp;
  const DAY = 86400, start = now - 60 * DAY, end = now + 300 * DAY;
  const CID = "QmYwAPJzv5CZsnA625s3Xf2nemtYgPpHdWEz79ojWnPbdG"; // realistic 46-char CIDv0
  const types = { Individual: 0, FamilyFloater: 1, Corporate: 2, Group: 3, Government: 4 };
  let n = 0;
  for (const [tname, t] of Object.entries(types)) {
    const pid = `SHI-${tname.slice(0, 3).toUpperCase()}-2026-00010${t}`;
    await gas("TX1a registerPolicy", reg.connect(insurer).registerPolicy(pid, t, 500000, t === 3 ? 10 : 0, start, end));
    const pk = keyOf(pid);
    const members = [`7392481605${10 + t}`, `7392481606${10 + t}`];
    await gas("TX1b registerMember (first, opens pool)", reg.connect(insurer).registerMember(pk, hashOf(members[0]), ethers.ZeroHash, start, end));
    await gas("TX1b registerMember (subsequent)", reg.connect(insurer).registerMember(pk, hashOf(members[1]), t === 2 ? hashOf(members[0]) : ethers.ZeroHash, start, end));
    // three claims per policy type: clean single-line, clean two-line, over-ceiling (flagged)
    const cases = [
      { codes: ["S050002"], amts: [20000], score: 12, label: "approve, 1 line" },
      { codes: ["S060001", "S110001"], amts: [25000, 10000], score: 20, label: "approve, 2 lines" },
      { codes: ["S060001"], amts: [32000], score: 18, label: "flag, 1 line" },
    ];
    for (const c of cases) {
      const total = c.amts.reduce((a, b) => a + b, 0);
      const r = await gas("TX2 initializeClaim", cl.connect(clerk).initializeClaim({
        patientAadhaarHash: hashOf(members[n++ % 2]), policyKey: pk, procedureCode: c.codes[0], claimedAmount: total,
        admissionDate: now - 2 * DAY, cidBill: CID, cidPrescription: CID, cidDischarge: CID }));
      const id = r.logs.map(l => { try { return cl.interface.parseLog(l); } catch { return null; } }).find(e => e && e.name === "ClaimInitialized").args.claimId;
      await gas("TX3 authenticateClaim", cl.connect(doctor).authenticateClaim(id));
      await gas("TX4 updateFraudScore", cl.connect(insurer).updateFraudScore(id, c.score));
      await gas(`TX5 adjudicateClaim (${c.label})`, adj.connect(insurer).adjudicateClaim(id, c.codes, c.amts));
      const rec = (await adj.getSettlement(id))[1];
      await gas("TX6 insurerReview (approve)", adj.connect(insurer).insurerReview(id, true, rec));
      await gas("TX7 settleClaim", adj.connect(insurer).settleClaim(id));
    }
  }
  const rows = Object.entries(out).map(([k, v]) => ({ step: k, n: v.length, min: Math.min(...v), mean: Math.round(v.reduce((a, b) => a + b, 0) / v.length), max: Math.max(...v) }));
  console.log(JSON.stringify(rows, null, 1));
  const m = (k) => rows.find(r => r.step.startsWith(k)).mean;
  const life = m("TX2") + m("TX3") + m("TX4") + m("TX5 adjudicateClaim (approve, 1") + m("TX6") + m("TX7");
  console.log("claim lifecycle TX2-TX7 mean gas:", life);
}
main().catch(e => { console.error(e); process.exit(1); });
