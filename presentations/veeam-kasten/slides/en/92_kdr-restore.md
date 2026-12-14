---
layout: default
num: '09 · Recovering Kasten'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · Recovering Kasten</div>

# First the catalog, then the <span class="accent">apps</span><span class="dot">.</span>

````md magic-move
```bash
# New cluster: same passphrase, then a fresh Kasten in the same namespace
kubectl create namespace kasten-io
kubectl create secret generic k10-dr-secret -n kasten-io --from-literal key='<PASSPHRASE>'
helm install k10 kasten/k10 -n kasten-io -f values.yaml

# Create a location profile for the KDR bucket (topic 2) – any name
kubectl apply -f profile-s3-immutable.yaml
```

```yaml
apiVersion: dr.kio.kasten.io/v1alpha1
kind: KastenDRRestore
metadata: { name: kdr-restore, namespace: kasten-io }
spec:
  sourceClusterInfo:
    profileName: s3-immutable
    sourceClusterID: 9ff3c728-2b8a-4337-8e92-ae9da755f2a8
    pointInTime: "2026-12-01T04:00:00Z"   # optional, immutable profiles only
  skipResources: "secrets"                # optional, e.g. secrets,profiles
```

```bash
kubectl get kastendrrestores.dr.kio.kasten.io -n kasten-io -w   # PHASE / STATE

# Then: bring apps back via RestoreAction (topic 7) – then clean up
kubectl delete kastendrrestores.dr.kio.kasten.io kdr-restore -n kasten-io

# Only at final cutover: the new instance takes over repository maintenance
kubectl delete configmap k10-dr-remove-to-get-ownership -n kasten-io
```
````

<v-clicks>
<ul class="tips">
  <li>Without <code>pointInTime</code>, <code>KastenDRRestore</code> takes the latest state – <code>KastenDRReview</code> lists all</li>
  <li>Restore ≠ cutover: the new Kasten does no maintenance until the ConfigMap is deleted</li>
  <li>Two instances with ownership of the same repository ⇒ backup data can be corrupted</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/dr "Recovering … via CLI", api/dr):
- Order per docs: k10-dr-secret with the same passphrase → install a fresh Kasten in the same namespace →
  location profile for the KDR storage → (optional KastenDRReview) → KastenDRRestore → delete both resources when
  done → restore cluster-scoped resources and apps. Reinstall in the same cluster: delete kasten-io first.
- KastenDRRestore dr.kio.kasten.io/v1alpha1: spec.sourceClusterInfo {profileName, sourceClusterID, pointInTime}
  (latest restore point "as of" pointInTime; pointInTime only with immutable profiles) OR
  spec.kastenDRReviewDetails {kastenDRReviewRef {name, namespace}, id}; spec.skipResources (e.g. "secrets,profiles").
  Only one KastenDRReview/KastenDRRestore allowed at a time.
- KastenDRReview lists restorePointList with version (v3 = Quick DR Local, v3.2_data = Exported Catalog,
  v3.2_metadata = No Catalog Snapshot, v2 = Legacy), id, localSnapshotTaken, validSnapshotAvailable,
  exportedCatalogAvailable.
- Ownership: a DR-restored Kasten performs no exclusive maintenance operations until
  `kubectl delete configmap --namespace=kasten-io k10-dr-remove-to-get-ownership`. Docs warning: multiple instances with
  ownership "can corrupt backup data" → only at final cutover, uninstall the source instance first.
  DR test in a second cluster: do NOT delete the ConfigMap.
- NFS/SMB profiles: the share must be mounted on all Kasten nodes in the recovery cluster.
- Cluster ID and pointInTime in the snippet are example values. YAML parsed with Python yaml.
-->
