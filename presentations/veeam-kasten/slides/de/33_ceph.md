---
layout: default
num: '03 · Ceph RBD & CephFS'
meta: 'Thema 3 · Export & Datamover'
---

<div class="page-label">03 · Storage-spezifisch</div>

# Ceph: <span class="accent">RBD</span> &amp; CephFS <Ocp label="ODF" />

````md magic-move
```bash
# RBD: Block-Mode-Export über die Rados-Block-Device-API
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin blockmount -s ocs-storagecluster-ceph-rbd
kubectl annotate storageclass ocs-storagecluster-ceph-rbd \
  k10.kasten.io/sc-supports-block-mode-exports=true
```

```bash
# CephFS: Snapshot als Shallow-Read-Only-Volume statt Vollkopie
kubectl get storageclass ocs-storagecluster-cephfs -o yaml \
  | yq '.metadata = {"name": "ocs-storagecluster-cephfs-shallow"}
        | .parameters.backingSnapshot = "true"' \
  | kubectl apply -f -

kubectl annotate storageclass ocs-storagecluster-cephfs-shallow \
  k10.kasten.io/sc-supports-read-only-mount="true"
# + Policy: exportData.overrides → exporterStorageClassName: …-shallow
```
````

<v-clicks>
<ul class="tips">
  <li>RBD-API liefert belegte Blöcke → kleinere, schnellere Exporte; <b>kein CBT</b> für Ceph-CSI-RBD-Snapshots</li>
  <li>CephFS ohne Shallow-Volume: Export klont den Snapshot vollständig → Zeit und Kapazität im Cluster</li>
  <li><Ocp /> SELinux-Level des App-Namespace wird beim Export automatisch übernommen – nichts zu tun</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12, install/storage (Abschnitt Ceph):
- K10 unterstützt Ceph RBD und CephFS über CSI (Rook ≥ v1.3.0).
- RBD: Block-Mode-Export "with the appropriate annotation on their StorageClass"; Rados Block Device API liefert
  allocated blocks → weniger Größe/Dauer; "Changed Block Tracking is not supported for Ceph CSI RBD snapshots".
  Doku zeigt Primer-Ausgabe "StorageClass ocs-storagecluster-ceph-rbd is annotated with
  'k10.kasten.io/sc-supports-block-mode-exports=true' … supported … via vendor APIs (Ceph Rados Block Device)".
- CephFS "Snapshots as Shallow Read-Only Volumes": eigene StorageClass als Kopie der regulären CephFS-SC mit
  parameters.backingSnapshot: "true", muss die K10-Anforderungen an CSI-SCs erfüllen; Policy-Override
  exportData.overrides (storageClassName: reguläre SC, exporterStorageClassName: Shallow-SC);
  Annotation k10.kasten.io/sc-supports-read-only-mount="true" an der Shallow-SC.
- "An Openshift cluster requires preserving SELinuxLevel of source namespace to Kanister Pod during the Export phase.
  This functionality always enabled in Veeam Kasten".
- VBR: Ceph RBD CSI gehört zu den Provisionern mit beschleunigten Incrementals Richtung VBR (install/storage).

yq: Ausdruck getestet mit python-yq (jq-Wrapper, gibt JSON aus – kubectl apply nimmt JSON); Syntax ist auch mikefarah/yq-v4-kompatibel. `.metadata = {name}` verwirft uid/resourceVersion/Annotations (auch eine evtl.
Default-Class-Annotation); provisioner, parameters (inkl. Secrets-Referenzen), reclaimPolicy etc. bleiben erhalten.

Hintergrund ceph-csi (nicht Kasten-Doku): Ein PVC aus einem CephFS-Snapshot ist ohne backingSnapshot ein
vollständiger Subvolume-Clone (Daten werden kopiert); backingSnapshot (ceph-csi ≥ 3.7) mountet den Snapshot
read-only ohne Kopie. ⚠️ prüfen: Support von backingSnapshot in der ODF-Version des Kunden.
Rook ohne ODF: SC-Namen typischerweise rook-ceph-block / rook-cephfs.
-->
