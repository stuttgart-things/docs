---
layout: default
num: '03 · Export StorageClass'
meta: 'Topic 3 · Export & Datamover'
---

<div class="page-label">03 · Export Parameters</div>

# Which StorageClass does the <span class="accent">clone</span> get<span class="dot">?</span>

````md magic-move
```yaml
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'                      # ≤ Policy frequency
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData:
        enabled: true                          # false = Snapshot reference only, not portable
        overrides:
          - storageClassName: ceph-rbd-retain  # source with reclaimPolicy: Retain
            enabled: true
            exporterStorageClassName: ceph-rbd # Delete → clones get cleaned up
          - storageClassName: cephfs
            enabled: true
            exporterStorageClassName: cephfs-shallow   # → next slide
    retention: { daily: 7, weekly: 4 }
```

```bash
# Without changing the Policy: export StorageClass per source StorageClass
kubectl annotate storageclass ceph-rbd-retain \
  k10.kasten.io/export-storage-class=ceph-rbd

# Backends with minimum size: temporary PVCs of this class ≥ 10Gi
kubectl annotate storageclass ceph-rbd \
  k10.kasten.io/minimumExportDiskSize=10Gi
```
````

<v-clicks>
<ul class="tips">
  <li>Precedence: <code>overrides</code> entry › <code>exporterStorageClassName</code> › SC annotation <code>export-storage-class</code> › source SC</li>
  <li>Annotated export SC does not exist ⇒ only a log warning, fallback to the source SC – no error, so verify</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12:
- api/policies: exportParameters.frequency (≤ Policy frequency), profile (required), exportData.enabled
  ("Backup portability setting to convert volume snapshots into an infrastructure-independent format"),
  exportData.exporterStorageClassName (SC for temporary PVCs, default: SC of the source volume),
  exportData.overrides[] with storageClassName / enabled / exporterStorageClassName,
  retention as a sibling of exportParameters (otherwise the Policy retention applies). Also blockModeProfile (VBR)
  and volumeSnapshots (non-portable only, AWS/Azure regions), hooks (preHook/onSuccess/onFailure).
- usage/protect: export settings control "export of snapshot data versus just a reference" (migration).
- api/actions "Configuring Alternate Export StorageClass": precedence (high → low):
  1. exportData.overrides entry for the source SC, 2. exportData.exporterStorageClassName,
  3. annotation k10.kasten.io/export-storage-class on the source SC, 4. source SC.
  If the annotated SC is missing: log warning, fallback, no export failure.
- k10.kasten.io/minimumExportDiskSize on the SC used to create temporary PVCs (units Ki…Ei, k…E);
  smaller source PVCs get the minimum size, larger ones keep their size. Introduced in 8.0.x (release notes).
- Excerpt shows only spec.actions; full Policy → Topic 4.

SC names generic (ceph-rbd, ceph-rbd-retain, cephfs). ODF: ocs-storagecluster-ceph-rbd / ocs-storagecluster-cephfs.
-->
