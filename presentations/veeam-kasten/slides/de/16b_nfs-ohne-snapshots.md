---
layout: default
num: '01 · NFS ohne Snapshots'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · NFS / RWX ohne Snapshots</div>

# Kein Snapshot? <span class="accent">Bewusst</span> entscheiden<span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:24%">Weg</th><th style="width:40%">Wie</th><th style="width:36%">Bewertung</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">PVC ausschließen</td><td>Policy-Filter auf <code>persistentvolumeclaims</code>, Daten sichert der Storage</td><td><b>Bevorzugt</b>, wenn der Storage selbst gesichert wird</td></tr>
    <tr><td class="col-aspect">App-Ebene</td><td>Kanister-Blueprint (Dump, rsync, tar) – Thema 5</td><td>Konsistent, braucht App-Wissen</td></tr>
    <tr><td class="col-aspect">Live-Read</td><td>Generic Storage Backup (RWO, Sidecar, Token) · Shareable Volume Backup (RWX)</td><td>Notlösung: langsam, nicht crash-konsistent, ignoriert Immutability</td></tr>
  </tbody>
</table>

```yaml
spec:                                # Policy: Manifeste sichern, NFS-PVC bewusst draußen
  actions:
  - action: backup
    backupParameters:
      filters:
        excludeResources:
        - { version: v1, resource: persistentvolumeclaims, name: uploads-nfs }
```

<v-clicks>
<ul class="tips">
  <li>Einfache NFS-Provisioner können keine Snapshots, Enterprise-NFS (z. B. NetApp Trident) schon – erst <code>kubectl get volumesnapshotclass</code></li>
  <li>Ohne passende VolumeSnapshotClass <b>schlagen</b> Snapshot-Operationen <b>fehl</b> – einmal ausprobieren und das Ergebnis dokumentieren</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (install/storage, install/generic, install/shareable-volume):
- install/storage: "if no VolumeSnapshotClass or more than one has the Veeam Kasten annotation, snapshot operations will fail."
  ⚠️ prüfen: genaues Verhalten einer Policy mit gemischten PVCs (Fehler der ganzen BackupAction vs. Warnung je Volume)
  im Testcluster – Ergebnis im Betriebshandbuch festhalten, damit niemand glaubt, die NFS-Daten seien dabei.
- Generic Storage Backup: Activation-Token vom Veeam-Support pro Cluster (genericStorageBackup.token, Cluster-ID = UID
  des Namespace default), Sidecar kanister-sidecar per Webhook (injectGenericVolumeBackupSidecar.enabled=true) oder
  k10tools k10genericbackup inject; Workload-Annotation k10.kasten.io/forcegenericbackup: "true".
- Shareable Volume Backup: StorageClass-Annotation k10.kasten.io/rwx-generic-backup="true", nur RWX + Filesystem-Mode,
  Doku: "the backup obtained will not be crash-consistent"; nicht mit NFS/SMB-Location-Profiles.
- Beide Live-Read-Varianten: Protection Period immutabler Profiles wird ignoriert (Block vs. File, Folie davor).
- Filter-Feld: backupParameters.filters.excludeResources (gleiches Schema wie includeResources, vgl. Restore-Filter Thema 7).
-->
