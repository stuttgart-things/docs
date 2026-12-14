---
layout: default
num: '01 · Block vs. File'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Storage Fundamentals</div>

# Block vs. <span class="accent">File</span><span class="dot">.</span>

<table class="mapping" style="margin-top: 20px;">
  <thead><tr><th style="width:18%"></th><th>Block storage · mostly RWO</th><th>File storage · RWX</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Examples</td><td>Ceph RBD, EBS, Azure Disk, vSphere CNS</td><td>CephFS, NFS, EFS</td></tr>
    <tr><td class="col-aspect">Snapshot</td><td>CSI VolumeSnapshot</td><td>CephFS: CSI · NFS: often none</td></tr>
    <tr><td class="col-aspect">Export</td><td>Filesystem mode (default) · Block mode, optionally with CBT</td><td>Filesystem mode · CephFS: snapshot as shallow RO volume</td></tr>
    <tr><td class="col-aspect">No snapshot</td><td>Generic Storage Backup (sidecar, token)</td><td>Shareable Volume Backup (live read)</td></tr>
  </tbody>
</table>

<div style="margin-top: 24px;">

```bash
# Block: enable block mode export – run primer check "blockmount" first
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash /dev/stdin blockmount -s <sc>
kubectl annotate storageclass <sc> k10.kasten.io/sc-supports-block-mode-exports=true

# File (RWX) without snapshot support: Shareable Volume Backup per StorageClass
kubectl annotate storageclass <rwx-sc> k10.kasten.io/rwx-generic-backup="true"
```

</div>

<v-clicks>
<ul class="tips">
  <li>Export mechanism follows the PVC's <code>volumeMode</code>: <code>Filesystem</code> → filesystem export, <code>Block</code> → block export (required for VBR as target)</li>
  <li>Live read without snapshot is not crash-consistent and ignores immutability → last resort only, quiesce via Blueprint if needed</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (install/storage, usage/protect, install/shareable-volume, install/generic):
- Export mechanism is chosen per volume based on volumeMode: Filesystem Mode Export (volumeMounts; clone from snapshot,
  temporary pod deduplicates/compresses/encrypts) vs. Block Mode Export (volumeDevices; reads blocks, with CBT
  incremental without client-side fingerprinting; uses provider APIs if available, otherwise a clone in block mode).
  Filesystem volumes can also be exported via block mode.
- Enable block mode: primer Block Mount Check, then StorageClass annotation
  k10.kasten.io/sc-supports-block-mode-exports=true (not needed for csi.vsphere.vmware.com).
  Primer syntax: checker "blockmount" with -s (k10_primer.sh).
- VBR as target forces block mode export for all volumes of the policy (enabled automatically).
- Ceph RBD: block mode export via the Rados Block Device API (less data/time), but NO CBT for Ceph CSI RBD snapshots.
  Primer output on ODF: "StorageClass ocs-storagecluster-ceph-rbd is supported by K10 in Block volume mode via vendor APIs".
- CephFS: "Snapshots as Shallow Read-Only Volumes" – dedicated StorageClass with backingSnapshot: "true",
  annotation k10.kasten.io/sc-supports-read-only-mount="true", policy exportData.overrides with exporterStorageClassName
  (details → Topic 3/4).
- Shareable Volume Backup: Filesystem mode + RWX only, StorageClass annotation k10.kasten.io/rwx-generic-backup="true",
  policy needs a Location Profile for Kanister Actions; temporary pod in the app namespace reads live.
  EFS (efs.csi.aws.com) dynamically provisioned: automatic. Not compatible with NFS/SMB Location Profiles.
  OpenShift: app namespace needs PSA enforce=privileged and `oc adm policy add-scc-to-user k10-scc
  system:serviceaccount:<app-ns>:default` (datamover needs CHOWN, DAC_OVERRIDE, FOWNER) → <Ocp> topic.
- Generic Storage Backup (RWO without snapshots): disabled by default, activation token per cluster from support
  (--set genericStorageBackup.token=…, cluster ID = UID of namespace default), Kanister sidecar via injection
  (injectGenericVolumeBackupSidecar.enabled) or manually. Docs: "must be used only in cases where migration to a CSI
  driver with snapshot support is not possible". Not for VMs.
- Both live-read variants: not crash-consistent; usable with immutable profiles, but the Protection Period is ignored.

Terminology for the audience: "Block vs. File" = storage type (RWO disk vs. shared filesystem);
volumeMode Block/Filesystem = how the PVC appears in the pod. An RBD volume is almost always volumeMode Filesystem
(ext4/xfs on the block device) – block mode export still works if the StorageClass is annotated.
-->
