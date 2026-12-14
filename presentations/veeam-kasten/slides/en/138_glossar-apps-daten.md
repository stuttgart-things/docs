---
layout: default
num: 'Glossary · Restore points & data'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · Restore points &amp; data</div>

# What was backed up – and <span class="accent">where</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Application<small>apps.kio · ns</small></td><td>Read-only view of a discovered app; deleted apps with data stay as <i>Deleted</i></td><td class="g-ex"><code v-pre>kubectl get applications.apps.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">RestorePoint<small>apps.kio · app ns</small></td><td>One point in time of an app – dies with the namespace</td><td class="g-ex"><code v-pre>kubectl get restorepoints -n shop --show-labels</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">RestorePointContent<small>apps.kio · cluster</small></td><td>Holds the actual artifacts; survives the namespace, a RestorePoint can be re-created from it</td><td class="g-ex"><code v-pre>restorePointContentRef: { name: … }</code></td><td class="ref" style="text-align: right">S2</td></tr>
    <tr><td class="g-term">ClusterRestorePoint<small>apps.kio · cluster</small></td><td>Point in time of cluster-scoped resources (from BackupClusterAction)</td><td class="g-ex"><code v-pre>kubectl get clusterrestorepoints.apps.kio.kasten.io</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">StorageRepository<small>repositories.kio · ns kasten-io</small></td><td>Kopia repository per profile and app; K10 creates it on the first export</td><td class="g-ex"><code v-pre>kubectl get storagerepositories -n kasten-io</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">FileRecoverySession<small>datamover.kio · app ns</small></td><td>Fetch single files from exported restore points via SFTP</td><td class="g-ex"><code v-pre>volumes: [{ restorePointName: …, pvcName: data }]</code></td><td class="ref" style="text-align: right">07</td></tr>
    <tr><td class="g-term">RepositoryServer (Request)<small>datamover.kio · ns</small></td><td>Internal repository server per app + profile; requests bind to it – do not create yourself</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
Application: developer preview, read-only, in the app's namespace; deleted apps with RestorePointContent show up in kasten-io with state Deleted.
RestorePoint vs. RestorePointContent: deleting the content resource removes the artifacts and the bound RestorePoints.
Re-creating a RestorePoint from its content = the route after `kubectl delete ns` (S2–S4).
StorageRepository: backendType kopia; spec.disableMaintenance / backgroundProcessTimeout (docs api/repositories).
RepositoryServer: per schema "per-backend CR (one per (appNamespace, profileName) pair)" with server pod, Service, NetworkPolicy;
RepositoryServerRequest "set by the workflow at creation time". Not in the API docs – internals only.
-->
