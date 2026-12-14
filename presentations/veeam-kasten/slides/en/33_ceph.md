---
layout: default
num: '03 · Ceph RBD & CephFS'
meta: 'Topic 3 · Export & Datamover'
---

<div class="page-label">03 · Storage-specific</div>

# Ceph: <span class="accent">RBD</span> &amp; CephFS <Ocp label="ODF" />

````md magic-move
```bash
# RBD: block mode export via the RADOS Block Device API
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin blockmount -s ocs-storagecluster-ceph-rbd
kubectl annotate storageclass ocs-storagecluster-ceph-rbd \
  k10.kasten.io/sc-supports-block-mode-exports=true
```

```bash
# CephFS: Snapshot as shallow read-only volume instead of full copy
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
  <li>RBD API returns allocated blocks → smaller, faster exports; <b>no CBT</b> for Ceph CSI RBD snapshots</li>
  <li>CephFS without shallow volume: export fully clones the Snapshot → time and capacity in the cluster</li>
  <li><Ocp /> SELinux level of the app namespace is carried over automatically on export – nothing to do</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12, install/storage (section Ceph):
- K10 supports Ceph RBD and CephFS via CSI (Rook ≥ v1.3.0).
- RBD: block mode export "with the appropriate annotation on their StorageClass"; RADOS Block Device API returns
  allocated blocks → smaller size/duration; "Changed Block Tracking is not supported for Ceph CSI RBD snapshots".
  Docs show primer output "StorageClass ocs-storagecluster-ceph-rbd is annotated with
  'k10.kasten.io/sc-supports-block-mode-exports=true' … supported … via vendor APIs (Ceph Rados Block Device)".
- CephFS "Snapshots as Shallow Read-Only Volumes": separate StorageClass as a copy of the regular CephFS SC with
  parameters.backingSnapshot: "true", must meet the K10 requirements for CSI SCs; Policy override
  exportData.overrides (storageClassName: regular SC, exporterStorageClassName: shallow SC);
  annotation k10.kasten.io/sc-supports-read-only-mount="true" on the shallow SC.
- "An Openshift cluster requires preserving SELinuxLevel of source namespace to Kanister Pod during the Export phase.
  This functionality always enabled in Veeam Kasten".
- VBR: Ceph RBD CSI is among the provisioners with accelerated incrementals towards VBR (install/storage).

yq: expression tested with python-yq (jq wrapper, outputs JSON – kubectl apply accepts JSON); syntax is also mikefarah/yq v4 compatible. `.metadata = {name}` drops uid/resourceVersion/annotations (including a possible
default-class annotation); provisioner, parameters (incl. secret references), reclaimPolicy etc. are preserved.

Background ceph-csi (not Kasten docs): a PVC from a CephFS snapshot without backingSnapshot is a
full subvolume clone (data is copied); backingSnapshot (ceph-csi ≥ 3.7) mounts the snapshot
read-only without a copy. ⚠️ verify: support for backingSnapshot in the customer's ODF version.
Rook without ODF: SC names typically rook-ceph-block / rook-cephfs.
-->
