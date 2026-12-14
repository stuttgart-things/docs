---
layout: default
num: '01 · Block vs. File'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Storage-Grundlagen</div>

# Block vs. <span class="accent">File</span><span class="dot">.</span>

<table class="mapping" style="margin-top: 20px;">
  <thead><tr><th style="width:18%"></th><th>Block-Storage · meist RWO</th><th>File-Storage · RWX</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Beispiele</td><td>Ceph RBD, EBS, Azure Disk, vSphere CNS</td><td>CephFS, NFS, EFS</td></tr>
    <tr><td class="col-aspect">Snapshot</td><td>CSI VolumeSnapshot</td><td>CephFS: CSI · NFS: oft keiner</td></tr>
    <tr><td class="col-aspect">Export</td><td>Filesystem-Mode (Default) · Block-Mode, ggf. mit CBT</td><td>Filesystem-Mode · CephFS: Snapshot als Shallow-RO-Volume</td></tr>
    <tr><td class="col-aspect">Ohne Snapshot</td><td>Generic Storage Backup (Sidecar, Token)</td><td>Shareable Volume Backup (Live-Read)</td></tr>
  </tbody>
</table>

<div style="margin-top: 24px;">

```bash
# Block: Block-Mode-Export freischalten – vorher Primer-Check "blockmount"
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash /dev/stdin blockmount -s <sc>
kubectl annotate storageclass <sc> k10.kasten.io/sc-supports-block-mode-exports=true

# File (RWX) ohne Snapshot-Support: Shareable Volume Backup pro StorageClass
kubectl annotate storageclass <rwx-sc> k10.kasten.io/rwx-generic-backup="true"
```

</div>

<v-clicks>
<ul class="tips">
  <li>Export-Mechanik folgt dem <code>volumeMode</code> des PVC: <code>Filesystem</code> → Filesystem-Export, <code>Block</code> → Block-Export (Pflicht für VBR als Ziel)</li>
  <li>Live-Read ohne Snapshot ist nicht crash-konsistent und ignoriert Immutability → nur Notlösung, ggf. mit Blueprint quiescen</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (install/storage, usage/protect, install/shareable-volume, install/generic):
- Export-Mechanismus wird pro Volume nach volumeMode gewählt: Filesystem Mode Export (volumeMounts; Klon aus Snapshot,
  temporärer Pod dedupliziert/komprimiert/verschlüsselt) vs. Block Mode Export (volumeDevices; liest Blöcke, mit CBT
  inkrementell ohne clientseitiges Fingerprinting; nutzt Provider-APIs falls vorhanden, sonst Klon im Block-Mode).
  Filesystem-Volumes können ebenfalls per Block-Mode exportiert werden.
- Block-Mode aktivieren: Primer Block Mount Check, dann StorageClass-Annotation
  k10.kasten.io/sc-supports-block-mode-exports=true (nicht nötig für csi.vsphere.vmware.com).
  Primer-Syntax: Checker "blockmount" mit -s (k10_primer.sh).
- VBR als Ziel erzwingt Block-Mode-Export für alle Volumes der Policy (wird automatisch aktiviert).
- Ceph RBD: Block-Mode-Export über die Rados Block Device API (weniger Daten/Zeit), aber KEIN CBT für Ceph-CSI-RBD-Snapshots.
  Primer-Ausgabe auf ODF: "StorageClass ocs-storagecluster-ceph-rbd is supported by K10 in Block volume mode via vendor APIs".
- CephFS: "Snapshots as Shallow Read-Only Volumes" – eigene StorageClass mit backingSnapshot: "true",
  Annotation k10.kasten.io/sc-supports-read-only-mount="true", Policy exportData.overrides mit exporterStorageClassName
  (Details → Thema 3/4).
- Shareable Volume Backup: nur Filesystem-Mode + RWX, StorageClass-Annotation k10.kasten.io/rwx-generic-backup="true",
  Policy braucht ein Location Profile für Kanister Actions; temporärer Pod im App-Namespace liest live.
  EFS (efs.csi.aws.com) dynamisch provisioniert: automatisch. Nicht kompatibel mit NFS/SMB-Location-Profiles.
  OpenShift: App-Namespace braucht PSA enforce=privileged und `oc adm policy add-scc-to-user k10-scc
  system:serviceaccount:<app-ns>:default` (Datamover braucht CHOWN, DAC_OVERRIDE, FOWNER) → <Ocp>-Thema.
- Generic Storage Backup (RWO ohne Snapshots): per Default deaktiviert, Aktivierungs-Token pro Cluster vom Support
  (--set genericStorageBackup.token=…, Cluster-ID = UID des Namespace default), Kanister-Sidecar per Injection
  (injectGenericVolumeBackupSidecar.enabled) oder manuell. Doku: "must be used only in cases where migration to a CSI
  driver with snapshot support is not possible". Nicht für VMs.
- Beide Live-Read-Varianten: nicht crash-konsistent; mit immutablen Profilen nutzbar, aber Protection Period wird ignoriert.

Begriffsklärung fürs Publikum: "Block vs. File" = Storage-Art (RWO-Disk vs. geteiltes Filesystem);
volumeMode Block/Filesystem = wie der PVC im Pod erscheint. Ein RBD-Volume ist fast immer volumeMode Filesystem
(ext4/xfs auf dem Block-Device) – Block-Mode-Export geht trotzdem, wenn die StorageClass annotiert ist.
-->
