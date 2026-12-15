---
layout: default
num: '10 · Restore tests'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Restore tests</div>

# A backup never restored is just a <span class="accent">hope</span><span class="dot">.</span>

```mermaid
flowchart LR
  T["Schedule<br/>nightly / weekly"] --> R["Restore latest<br/>export → test namespace<br/>or test cluster"]
  R --> H{"Workloads<br/>healthy?"}
  H -->|yes| V["Verification job<br/>tables · rows ·<br/>newest entry"]
  V -->|ok| C["clean up"]
  H -->|no| A["Alert"]
  V -->|mismatch| A
```

<v-clicks>
<ul class="tips">
  <li>Kasten only reports “restore completed” – whether the <b>data</b> is right is checked by your own job (query the DB, sample files)</li>
  <li>Built in and schedulable: import policy with a <code>restore</code> action on a test cluster · <code>ValidateAction</code> checks the repository</li>
  <li>1–2× per year a real DR drill with people, timing and a written record – evidence for audits</li>
</ul>
</v-clicks>

<!--
The biggest gap in many environments: nothing was ever restored.

Docs 9.0.12: there is no built-in "restore test policy" for the same cluster.
Building blocks:
1. Test cluster (or second cluster): import policy with importParameters + restore action (restoreParameters.targetNamespace)
   – hourly/daily, fetches the latest exports and restores them (Topic 9, export/import). A real test of the export
   incl. passkey/receiveString.
2. Same cluster: CronJob (same pattern as restore-latest.sh, Topic 9) → RestoreAction into shop-restoretest; mind the pitfalls
   (Ingress hostnames, external connections, jobs → transforms/filters, Topic 7/8). Delete the namespace afterwards.
3. ValidateAction on an exported RestorePoint: Metadata Only (verifyFilesPercent: 0) or Full Data Scan (100) –
   checks readability in the repository, does not start the app. Can be created manually.
   Verified in the test cluster (K10 9.0.12, 2026-12-15): manual ValidateAction on an exported RestorePoint with volumeDataCheckOptions.verifyFilesPercent: "100"
   (string!) → Complete, result per volume in status.actionDetails.volumeDataCheckResult (errCount, readFileCount).
   A policy with `- action: validate` is accepted (validation Success), Kasten orders it before the export – but no
   ValidateAction is created. Undocumented → do not rely on it for restore tests; ask Veeam support if needed.
Verification (examples): psql -c "select count(*) from orders" against an expected value; max(created_at) >= yesterday;
sha256sum samples for files. Failure → exit code ≠ 0 → kube_job_status_failed → alert.
DR drill: scenario (cluster gone), roles, RTO/RPO timing, written record, lessons learned – relevant for public-sector
audits (e.g. BSI IT-Grundschutz CON.3).
-->
