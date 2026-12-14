---
layout: default
num: 'Glossary · actions.kio II'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · actions.kio II</div>

# Actions: <span class="accent">clean up</span> &amp; check<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">RetireAction<small>cluster</small></td><td>Deletes restore point data once no policy keeps it – created by K10 itself</td><td class="g-ex"><code v-pre>kubectl get retireactions.actions.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ValidateAction<small>app ns</small></td><td>Checks a restore point; optionally reads a share of the files</td><td class="g-ex"><code v-pre>volumeDataCheckOptions: { verifyFilesPercent: 10 }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ReportAction<small>ns kasten-io</small></td><td>Creates a report over a time window</td><td class="g-ex"><code v-pre>statsIntervalDays: 1</code></td><td class="ref" style="text-align: right">10</td></tr>
    <tr><td class="g-term">UpgradeAction<small>ns kasten-io</small></td><td>Upgrades the backup data/metadata of a repository to a new format</td><td class="g-ex"><code v-pre>subject: { kind: StorageRepository, … }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">BackupClusterAction<small>cluster</small></td><td>Backs up cluster-scoped resources (CRDs, ClusterRoles …) → ClusterRestorePoint</td><td class="g-ex"><code v-pre>kubectl get backupclusteractions.actions.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">RestoreClusterAction<small>cluster</small></td><td>Restores cluster-scoped resources from a ClusterRestorePoint</td><td class="g-ex"><code v-pre>subject: { kind: ClusterRestorePoint, … }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">StageAction<small>ns</small></td><td>Present in the cluster, <i>not in the 9.0.12 docs</i> – do not use</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
Scope per api-resources: RetireAction, BackupClusterAction, RestoreClusterAction cluster-scoped; the rest namespaced.
RetireAction: created when a RestorePointContent is deleted via the API or no policy run keeps the restore point any more.
ValidateAction: subject kind RestorePoint; verifyFilesPercent 0 = metadata only (docs.kasten.io/latest/api/restorepoints).
ReportAction: statsIntervalDays/-Hours; the dashboard creates the report policy (topic 10).
UpgradeAction: subject export policy or StorageRepository (docs api/actions, read as a summary).
BackupClusterAction example: filter matchers as in policies; field names via kubectl explain (filters, subject, scheduledTime).
StageAction: schema has subject, filters, transformations, scheduledTime, actionPodSpec – no docs, no known support path.
-->
