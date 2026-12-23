// Table VI (recorded claims). Read-only. Run from the repository root:
//   node paper/experiments/recorded_claims.js "%CD%\insurance-portal\backend"
// Read-only: list stored claim scoring records from the insurer DB.
const path = require('path')
require('dns').setServers(['8.8.8.8','1.1.1.1'])
const root = process.argv[2]
require(path.join(root, 'node_modules/dotenv')).config({ path: path.join(root, '.env') })
const mongoose = require(path.join(root, 'node_modules/mongoose'))
;(async () => {
  await mongoose.connect(process.env.MONGODB_URI, { serverSelectionTimeoutMS: 15000 })
  const db = mongoose.connection.db
  const cols = (await db.listCollections().toArray()).map(c => c.name)
  console.log('DB', db.databaseName, 'collections', cols.join(','))
  for (const name of cols.filter(c => /claim/i.test(c))) {
    const docs = await db.collection(name).find({}).sort({ createdAt: 1 }).toArray()
    console.log(`\n== ${name}: ${docs.length}`)
    for (const d of docs) {
      console.log(JSON.stringify({
        id: d.blockchainClaimId, created: d.createdAt && new Date(d.createdAt).toISOString().slice(0, 16),
        updated: d.updatedAt && new Date(d.updatedAt).toISOString().slice(0, 16),
        status: d.status, score: d.fraudScore, comp: d.scoreComponents, fired: d.firedSignals, unver: d.unverifiedSignals,
        type: d.policyType, amt: d.claimedAmount, icd: d.icdCode, review: d.reviewDecision, approved: d.approvedAmount,
        recommended: d.recommendedAmount, reports: (d.patientReports || []).length,
      }))
    }
  }
  await mongoose.disconnect()
})().catch(e => { console.error('ERR', e.message); process.exit(1) })
