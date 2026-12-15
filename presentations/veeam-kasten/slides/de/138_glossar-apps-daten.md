---
layout: default
num: 'Glossar · Restore Points & Daten'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · Restore Points &amp; Daten</div>

# Was gesichert wurde – und <span class="accent">wo</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Application<small>apps.kio · ns</small></td><td>Read-only Sicht auf eine erkannte App; gelöschte Apps mit Daten bleiben als <i>Deleted</i></td><td class="g-ex"><code v-pre>kubectl get applications.apps.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">RestorePoint<small>apps.kio · ns der App</small></td><td>Ein Zeitpunkt einer App – stirbt mit dem Namespace</td><td class="g-ex"><code v-pre>kubectl get restorepoints -n shop --show-labels</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">RestorePointContent<small>apps.kio · cluster</small></td><td>Hält die eigentlichen Artefakte; überlebt den Namespace, daraus lässt sich ein RestorePoint neu anlegen</td><td class="g-ex"><code v-pre>restorePointContentRef: { name: … }</code></td><td class="ref" style="text-align: right">S2</td></tr>
    <tr><td class="g-term">ClusterRestorePoint<small>apps.kio · cluster</small></td><td>Zeitpunkt der cluster-scoped Ressourcen (aus BackupClusterAction)</td><td class="g-ex"><code v-pre>kubectl get clusterrestorepoints.apps.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">StorageRepository<small>repositories.kio · ns kasten-io</small></td><td>Kopia-Repository je Profile und App; legt K10 beim ersten Export an</td><td class="g-ex"><code v-pre>kubectl get storagerepositories -n kasten-io</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">FileRecoverySession<small>datamover.kio · ns der App</small></td><td>Einzelne Dateien aus exportierten Restore Points per SFTP holen</td><td class="g-ex"><code v-pre>volumes: [{ restorePointName: …, pvcName: data }]</code></td><td class="ref" style="text-align: right">07</td></tr>
    <tr><td class="g-term">RepositoryServer (Request)<small>datamover.kio · ns</small></td><td>Interner Repository-Server je App + Profile; Requests binden sich daran – nicht selbst anlegen</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
Application: developer preview, read-only, im Namespace der App; gelöschte Apps mit RestorePointContent stehen in kasten-io mit state Deleted.
RestorePoint vs. RestorePointContent: Löschen der Content-Ressource entfernt die Artefakte und die gebundenen RestorePoints.
RestorePoint aus Content neu anlegen = Weg nach `kubectl delete ns` (S2–S4).
StorageRepository: backendType kopia; spec.disableMaintenance / backgroundProcessTimeout (docs api/repositories).
RepositoryServer: laut Schema "per-backend CR (one per (appNamespace, profileName) pair)" mit Server-Pod, Service, NetworkPolicy;
RepositoryServerRequest "set by the workflow at creation time". Nicht in der API-Doku – reine Interna.
-->
