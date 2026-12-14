---
layout: default
num: '01 · CSI & VolumeSnapshots'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Storage-Grundlagen</div>

# CSI-<span class="accent">Snapshots</span><span class="dot">.</span>

````md magic-move
```bash
# Snapshot-API vorhanden? (CRDs + snapshot-controller kommen NICHT mit Vanilla-K8s)
kubectl get crd | grep snapshot.storage.k8s.io
kubectl get volumesnapshotclass
kubectl get storageclass
```

```bash
# K10 nutzt pro CSI-Treiber genau EINE annotierte VolumeSnapshotClass
kubectl annotate volumesnapshotclass <vsc> k10.kasten.io/is-snapshot-class=true

# Prüfen: welche Klassen sind markiert – und für welchen Treiber?
kubectl get volumesnapshotclass -o json | jq -r '.items[]
  | select(.metadata.annotations["k10.kasten.io/is-snapshot-class"]=="true")
  | "\(.metadata.name)\t\(.driver)"'
```

```bash
# Alternative: Klasse pro StorageClass festnageln
kubectl annotate storageclass <sc> k10.kasten.io/volume-snapshot-class=<vsc>

# Roundtrip-Test: PVC → Snapshot → Restore → Daten vergleichen
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin csi -s <sc>
```
````

<v-clicks>
<ul class="tips">
  <li>Keine oder mehrere annotierte Klassen pro Treiber ⇒ Snapshot-Operationen schlagen fehl</li>
  <li>CSI-Snapshots sind <b>kein Backup</b>: Namespace weg ⇒ VolumeSnapshot weg ⇒ Content + Storage-Snapshot weg → erst der Export zählt</li>
  <li>Migration zwischen Clustern: VolumeSnapshotClass-Namen müssen auf beiden Seiten identisch sein</li>
  <li><Ocp label="ODF" /> Snapshot-Controller + VolumeSnapshotClasses für RBD/CephFS kommen mit – nur die Annotation fehlt</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12, install/storage (Abschnitt CSI):
- Anforderungen: CSI-Treiber mit Volume-Snapshot-Support, csi-snapshotter ≥ v1.2.2.
- Annotation k10.kasten.io/is-snapshot-class: "true" auf der VolumeSnapshotClass; Befehl `kubectl annotate
  volumesnapshotclass ${VSC_NAME} k10.kasten.io/is-snapshot-class=true` und jq-Check aus der Doku (auf der Folie
  um die Treiber-Spalte erweitert).
- "Verify that only one VolumeSnapshotClass per storage provisioner has the Veeam Kasten annotation. Currently, if no
  VolumeSnapshotClass or more than one has the Veeam Kasten annotation, snapshot operations will fail."
- Alternative: StorageClass-Annotation k10.kasten.io/volume-snapshot-class: "<VSC_NAME>".
- "CSI snapshots are not durable": namespaced VolumeSnapshot + cluster-scoped VolumeSnapshotContent; mit
  deletionPolicy Delete führt das Löschen von Volume/Namespace zur kaskadierenden Löschung des Storage-Snapshots;
  manche Storage-Systeme löschen Snapshots sogar zwangsweise mit dem Volume.
- K10 klont die VolumeSnapshotClass mit DeletionPolicy Retain und nutzt den Klon beim Restore, damit der
  VolumeSnapshotContent nicht versehentlich gelöscht wird.
- Migration: "ensure that the VolumeSnapshotClass names match between both clusters".
- Primer: `… | bash /dev/stdin csi -s ${STORAGE_CLASS}` (siehe Pre-Flight-Folie).

Hintergrund (generisch Kubernetes, nicht Kasten-Doku): VolumeSnapshot-CRDs und snapshot-controller stammen aus
kubernetes-csi/external-snapshotter und werden von der Distribution oder manuell installiert; API snapshot.storage.k8s.io/v1.
⚠️ prüfen beim Kunden (ODF): Namen der mitgelieferten Klassen, typisch ocs-storagecluster-rbdplugin-snapclass /
ocs-storagecluster-cephfsplugin-snapclass – mit `oc get volumesnapshotclass` verifizieren.
Ceph: K10 unterstützt RBD und CephFS über CSI; Rook erst ab v1.3.0.
Details zu Export-Mechanik, Export-StorageClass und Ceph-spezifischen Optionen → Thema 3 (Export & Datamover).
-->
