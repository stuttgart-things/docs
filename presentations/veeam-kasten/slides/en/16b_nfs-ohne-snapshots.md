---
layout: default
num: '01 · NFS without snapshots'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · NFS / RWX without snapshots</div>

# No snapshot? Decide <span class="accent">deliberately</span><span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:24%">Option</th><th style="width:40%">How</th><th style="width:36%">Assessment</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Exclude the PVC</td><td>Policy filter on <code>persistentvolumeclaims</code>, storage protects the data</td><td><b>Preferred</b> if the storage itself is backed up</td></tr>
    <tr><td class="col-aspect">App level</td><td>Kanister Blueprint (dump, rsync, tar) – Topic 5</td><td>Consistent, needs app knowledge</td></tr>
    <tr><td class="col-aspect">Live read</td><td>Generic Storage Backup (RWO, sidecar, token) · Shareable Volume Backup (RWX)</td><td>Last resort: slow, not crash-consistent, ignores immutability</td></tr>
  </tbody>
</table>

```yaml
spec:                                # Policy: protect manifests, NFS PVC deliberately left out
  actions:
  - action: backup
    backupParameters:
      filters:
        excludeResources:
        - { version: v1, resource: persistentvolumeclaims, name: uploads-nfs }
```

<v-clicks>
<ul class="tips">
  <li>Simple NFS provisioners cannot snapshot, enterprise NFS (e.g. NetApp Trident) can – start with <code>kubectl get volumesnapshotclass</code></li>
  <li>One PVC without a VolumeSnapshotClass fails the <b>whole</b> BackupAction – no restore point, export skipped</li>
  <li>Restore into a new namespace: excluded PVCs must exist there <b>beforehand</b>, otherwise it fails</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (install/storage, install/generic, install/shareable-volume):
- install/storage: "if no VolumeSnapshotClass or more than one has the Veeam Kasten annotation, snapshot operations will fail."
  Verified in the test cluster (K10 9.0.12, 2026-12-15): namespace with NFS PVC (with snapshot class) + openebs-hostpath PVC (without) → BackupAction Failed
  ("Volume Snapshots are not supported for this storage provider"), no restore point, ExportAction Skipped – after retries.
  With excludeResources on the PVC: Complete. A restore into a new namespace then fails: "All the excluded PVCs must
  already be there in the target namespace" → create the PVC first (or via the storage restore), then Complete.
- Generic Storage Backup: activation token from Veeam support per cluster (genericStorageBackup.token, cluster ID = UID
  of namespace default), sidecar kanister-sidecar via webhook (injectGenericVolumeBackupSidecar.enabled=true) or
  k10tools k10genericbackup inject; workload annotation k10.kasten.io/forcegenericbackup: "true".
- Shareable Volume Backup: StorageClass annotation k10.kasten.io/rwx-generic-backup="true", RWX + filesystem mode only,
  docs: "the backup obtained will not be crash-consistent"; not with NFS/SMB Location Profiles.
- Both live-read variants: the protection period of immutable profiles is ignored (Block vs. File, previous slide).
- Filter field: backupParameters.filters.excludeResources (same schema as includeResources, cf. restore filters Topic 7).
-->
