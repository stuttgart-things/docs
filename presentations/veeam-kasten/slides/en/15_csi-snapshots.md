---
layout: default
num: '01 · CSI & VolumeSnapshots'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Storage Fundamentals</div>

# CSI <span class="accent">Snapshots</span><span class="dot">.</span>

````md magic-move
```bash
# Snapshot API present? (CRDs + snapshot-controller do NOT ship with vanilla K8s)
kubectl get crd | grep snapshot.storage.k8s.io
kubectl get volumesnapshotclass
kubectl get storageclass
```

```bash
# K10 uses exactly ONE annotated VolumeSnapshotClass per CSI driver
kubectl annotate volumesnapshotclass <vsc> k10.kasten.io/is-snapshot-class=true

# Check: which classes are marked – and for which driver?
kubectl get volumesnapshotclass -o json | jq -r '.items[]
  | select(.metadata.annotations["k10.kasten.io/is-snapshot-class"]=="true")
  | "\(.metadata.name)\t\(.driver)"'
```

```bash
# Alternative: pin the class per StorageClass
kubectl annotate storageclass <sc> k10.kasten.io/volume-snapshot-class=<vsc>

# Roundtrip test: PVC → Snapshot → Restore → compare data
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin csi -s <sc>
```
````

<v-clicks>
<ul class="tips">
  <li>No or multiple annotated classes per driver ⇒ snapshot operations fail</li>
  <li>CSI snapshots are <b>not a backup</b>: namespace gone ⇒ VolumeSnapshot gone ⇒ content + storage snapshot gone → only the export counts</li>
  <li>Migration between clusters: VolumeSnapshotClass names must be identical on both sides</li>
  <li><Ocp label="ODF" /> Snapshot controller + VolumeSnapshotClasses for RBD/CephFS are included – only the annotation is missing</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12, install/storage (CSI section):
- Requirements: CSI driver with volume snapshot support, csi-snapshotter ≥ v1.2.2.
- Annotation k10.kasten.io/is-snapshot-class: "true" on the VolumeSnapshotClass; command `kubectl annotate
  volumesnapshotclass ${VSC_NAME} k10.kasten.io/is-snapshot-class=true` and jq check from the docs (extended on the slide
  with the driver column).
- "Verify that only one VolumeSnapshotClass per storage provisioner has the Veeam Kasten annotation. Currently, if no
  VolumeSnapshotClass or more than one has the Veeam Kasten annotation, snapshot operations will fail."
- Alternative: StorageClass annotation k10.kasten.io/volume-snapshot-class: "<VSC_NAME>".
- "CSI snapshots are not durable": namespaced VolumeSnapshot + cluster-scoped VolumeSnapshotContent; with
  deletionPolicy Delete, deleting the volume/namespace cascades to deleting the storage snapshot;
  some storage systems even force-delete snapshots together with the volume.
- K10 clones the VolumeSnapshotClass with DeletionPolicy Retain and uses the clone on restore, so that the
  VolumeSnapshotContent is not deleted accidentally.
- Migration: "ensure that the VolumeSnapshotClass names match between both clusters".
- Primer: `… | bash /dev/stdin csi -s ${STORAGE_CLASS}` (see Pre-Flight slide).

Background (generic Kubernetes, not Kasten docs): VolumeSnapshot CRDs and snapshot-controller come from
kubernetes-csi/external-snapshotter and are installed by the distribution or manually; API snapshot.storage.k8s.io/v1.
⚠️ verify at the customer (ODF): names of the bundled classes, typically ocs-storagecluster-rbdplugin-snapclass /
ocs-storagecluster-cephfsplugin-snapclass – verify with `oc get volumesnapshotclass`.
Ceph: K10 supports RBD and CephFS via CSI; Rook only from v1.3.0.
Details on export mechanics, export StorageClass and Ceph-specific options → Topic 3 (Export & Datamover).
-->
