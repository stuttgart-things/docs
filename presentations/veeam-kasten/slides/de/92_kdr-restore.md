---
layout: default
num: '09 · Kasten wiederherstellen'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · Kasten wiederherstellen</div>

# Erst der Katalog, dann die <span class="accent">Apps</span><span class="dot">.</span>

````md magic-move
```bash
# Neuer Cluster: gleiche Passphrase, dann frisches Kasten im selben Namespace
kubectl create namespace kasten-io
kubectl create secret generic k10-dr-secret -n kasten-io --from-literal key='<PASSPHRASE>'
helm install k10 kasten/k10 -n kasten-io -f values.yaml

# Location Profile auf den KDR-Bucket anlegen (Thema 2) – Name frei wählbar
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
    pointInTime: "2026-12-01T04:00:00Z"   # optional, nur immutable Profiles
  skipResources: "secrets"                # optional, z. B. secrets,profiles
```

```bash
kubectl get kastendrrestores.dr.kio.kasten.io -n kasten-io -w   # PHASE / STATE

# Danach: Apps per RestoreAction zurückholen (Thema 7) – dann aufräumen
kubectl delete kastendrrestores.dr.kio.kasten.io kdr-restore -n kasten-io

# Erst beim endgültigen Umschalten: neue Instanz übernimmt Repository-Wartung
kubectl delete configmap k10-dr-remove-to-get-ownership -n kasten-io
```
````

<v-clicks>
<ul class="tips">
  <li>Ohne <code>pointInTime</code> nimmt <code>KastenDRRestore</code> den neuesten Stand – <code>KastenDRReview</code> listet alle</li>
  <li>Restore ≠ Umschalten: der neue Kasten übernimmt keine Wartung, bis die ConfigMap gelöscht ist</li>
  <li>Zwei Instanzen mit Ownership auf demselben Repository ⇒ Backup-Daten können zerstört werden</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/dr "Recovering … via CLI", api/dr):
- Reihenfolge laut Doku: k10-dr-secret mit derselben Passphrase → frisches Kasten im selben Namespace installieren →
  Location Profile auf den KDR-Speicher → (optional KastenDRReview) → KastenDRRestore → beide Ressourcen nach Abschluss
  löschen → cluster-scoped Ressourcen und Apps wiederherstellen. Reinstall im selben Cluster: kasten-io vorher löschen.
- KastenDRRestore dr.kio.kasten.io/v1alpha1: spec.sourceClusterInfo {profileName, sourceClusterID, pointInTime}
  (latest restore point "as of" pointInTime; pointInTime nur bei immutable Profiles) ODER
  spec.kastenDRReviewDetails {kastenDRReviewRef {name, namespace}, id}; spec.skipResources (z. B. "secrets,profiles").
  Nur je eine KastenDRReview/KastenDRRestore gleichzeitig erlaubt.
- KastenDRReview listet restorePointList mit version (v3 = Quick DR Local, v3.2_data = Exported Catalog,
  v3.2_metadata = No Catalog Snapshot, v2 = Legacy), id, localSnapshotTaken, validSnapshotAvailable,
  exportedCatalogAvailable.
- Ownership: DR-restored Kasten führt keine exklusiven Wartungsoperationen aus, bis
  `kubectl delete configmap --namespace=kasten-io k10-dr-remove-to-get-ownership`. Doku-Warnung: mehrere Instanzen mit
  Ownership "can corrupt backup data" → nur bei endgültigem Cutover, Quellinstanz vorher deinstallieren.
  DR-Test in einem Zweitcluster: ConfigMap NICHT löschen.
- NFS/SMB-Profile: Share muss im Recovery-Cluster auf allen Kasten-Nodes gemountet sein.
- Cluster-ID und pointInTime im Snippet sind Beispielwerte. YAML mit Python yaml geparst.
-->
