---
layout: default
num: 'Glossar · actions.kio II'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · actions.kio II</div>

# Actions: <span class="accent">aufräumen</span> &amp; prüfen<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">RetireAction<small>cluster</small></td><td>Löscht Restore-Point-Daten, wenn keine Policy sie mehr hält – legt K10 selbst an</td><td class="g-ex"><code v-pre>kubectl get retireactions.actions.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ValidateAction<small>ns der App</small></td><td>Prüft einen Restore Point; optional einen Anteil der Dateien lesen</td><td class="g-ex"><code v-pre>volumeDataCheckOptions: { verifyFilesPercent: 10 }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ReportAction<small>ns kasten-io</small></td><td>Erzeugt einen Report über ein Zeitfenster</td><td class="g-ex"><code v-pre>statsIntervalDays: 1</code></td><td class="ref" style="text-align: right">10</td></tr>
    <tr><td class="g-term">UpgradeAction<small>ns kasten-io</small></td><td>Hebt Backup-Daten/Metadaten eines Repositorys auf ein neues Format</td><td class="g-ex"><code v-pre>subject: { kind: StorageRepository, … }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">BackupClusterAction<small>cluster</small></td><td>Sichert cluster-scoped Ressourcen (CRDs, ClusterRoles …) → ClusterRestorePoint</td><td class="g-ex"><code v-pre>kubectl get backupclusteractions.actions.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">RestoreClusterAction<small>cluster</small></td><td>Stellt cluster-scoped Ressourcen aus einem ClusterRestorePoint wieder her</td><td class="g-ex"><code v-pre>subject: { kind: ClusterRestorePoint, … }</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">StageAction<small>ns</small></td><td>Im Cluster vorhanden, <i>nicht in der Doku 9.0.12</i> – nicht verwenden</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
Scope laut api-resources: RetireAction, BackupClusterAction, RestoreClusterAction cluster-scoped; Rest namespaced.
RetireAction: entsteht, wenn eine RestorePointContent über die API gelöscht wird oder kein Policy-Lauf den Restore Point mehr hält.
ValidateAction: subject kind RestorePoint; verifyFilesPercent 0 = nur Metadaten (docs.kasten.io/latest/api/restorepoints).
ReportAction: statsIntervalDays/-Hours; Report-Policy legt das Dashboard an (Thema 10).
UpgradeAction: subject Export-Policy oder StorageRepository (docs api/actions, zusammengefasst gelesen).
BackupClusterAction-Beispiel: Filter-Matcher wie in Policies; Feldnamen per kubectl explain (filters, subject, scheduledTime).
StageAction: Schema enthält subject, filters, transformations, scheduledTime, actionPodSpec – keine Doku, kein Support-Pfad bekannt.
-->
