---
layout: default
num: '03 · Export-StorageClass'
meta: 'Thema 3 · Export & Datamover'
---

<div class="page-label">03 · Export-Parameter</div>

# Welche StorageClass bekommt der <span class="accent">Klon</span><span class="dot">?</span>

````md magic-move
```yaml
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'                      # ≤ Policy-Frequenz
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData:
        enabled: true                          # false = nur Snapshot-Referenz, nicht portabel
        overrides:
          - storageClassName: ceph-rbd-retain  # Quelle mit reclaimPolicy: Retain
            enabled: true
            exporterStorageClassName: ceph-rbd # Delete → Klone werden aufgeräumt
          - storageClassName: cephfs
            enabled: true
            exporterStorageClassName: cephfs-shallow   # → nächste Folie
    retention: { daily: 7, weekly: 4 }
```

```bash
# Ohne Policy-Änderung: Export-StorageClass pro Quell-StorageClass
kubectl annotate storageclass ceph-rbd-retain \
  k10.kasten.io/export-storage-class=ceph-rbd

# Backends mit Mindestgröße: temporäre PVCs dieser Klasse ≥ 10Gi
kubectl annotate storageclass ceph-rbd \
  k10.kasten.io/minimumExportDiskSize=10Gi
```
````

<v-clicks>
<ul class="tips">
  <li>Vorrang: <code>overrides</code>-Eintrag › <code>exporterStorageClassName</code> › SC-Annotation <code>export-storage-class</code> › Quell-SC</li>
  <li>Annotierte Export-SC existiert nicht ⇒ nur Warnung im Log, Fallback auf die Quell-SC – kein Fehler, also prüfen</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12:
- api/policies: exportParameters.frequency (≤ Policy-Frequenz), profile (Pflicht), exportData.enabled
  ("Backup portability setting to convert volume snapshots into an infrastructure-independent format"),
  exportData.exporterStorageClassName (SC für temporäre PVCs, Default: SC des Quell-Volumes),
  exportData.overrides[] mit storageClassName / enabled / exporterStorageClassName,
  retention als Geschwister von exportParameters (sonst gilt die Policy-Retention). Außerdem blockModeProfile (VBR)
  und volumeSnapshots (nur non-portable, AWS/Azure-Regionen), hooks (preHook/onSuccess/onFailure).
- usage/protect: Export-Einstellungen steuern "export of snapshot data versus just a reference" (Migration).
- api/actions "Configuring Alternate Export StorageClass": Precedence (hoch → niedrig):
  1. exportData.overrides-Eintrag zur Quell-SC, 2. exportData.exporterStorageClassName,
  3. Annotation k10.kasten.io/export-storage-class an der Quell-SC, 4. Quell-SC.
  Fehlt die annotierte SC: Warnung im Log, Fallback, kein Export-Fehler.
- k10.kasten.io/minimumExportDiskSize an der SC, mit der temporäre PVCs erzeugt werden (Einheiten Ki…Ei, k…E);
  kleinere Quell-PVCs bekommen die Mindestgröße, größere behalten ihre Größe. Eingeführt in 8.0.x (Release Notes).
- Ausschnitt zeigt nur spec.actions; vollständige Policy → Thema 4.

SC-Namen generisch (ceph-rbd, ceph-rbd-retain, cephfs). ODF: ocs-storagecluster-ceph-rbd / ocs-storagecluster-cephfs.
-->
