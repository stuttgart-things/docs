---
layout: default
num: '09 · Kasten DR'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · Kasten DR</div>

# Kasten sichert sich <span class="accent">selbst</span><span class="dot">.</span>

````md magic-move
```bash
# Passphrase für die KDR-Verschlüsselung (AES-256-GCM) – außerhalb des Clusters aufbewahren!
kubectl create secret generic k10-dr-secret -n kasten-io --from-literal key='<PASSPHRASE>'

# Cluster-ID = UID des default-Namespace – wird für jeden Restore gebraucht
kubectl get namespace default -o jsonpath='{.metadata.uid}{"\n"}'
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: k10-disaster-recovery-policy, namespace: kasten-io }
spec:
  frequency: '@hourly'               # so oft wie die Policy mit dem kleinsten RPO
  retention: { hourly: 4, daily: 1, weekly: 1, monthly: 1, yearly: 1 }
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In, values: [kasten-io] }
  actions:
  - action: backup
    backupParameters:
      filters: {}
      profile: { name: s3-immutable, namespace: kasten-io }
  kdrSnapshotConfiguration:
    takeLocalCatalogSnapshot: true   # Quick DR (Local Catalog Snapshot), Default
```
````

<v-clicks>
<ul class="tips">
  <li>Ohne <b>Cluster-ID + Passphrase + Profile-Zugang</b> außerhalb des Clusters ist der Katalog verloren</li>
  <li>Immutable Profile empfohlen – Veeam Repository ist als KDR-Ziel nicht erlaubt</li>
  <li>Quick DR (Default seit 8.0): Local Snapshot nur in-place nutzbar – <code>exportCatalogSnapshot</code> für andere Cluster</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/dr):
- CLI: `kubectl create secret generic k10-dr-secret --namespace kasten-io --from-literal key=<PASSPHRASE>`; alternativ
  source=vault|aws|azure mit weiteren Keys. Cluster-ID: `kubectl get namespace default -o jsonpath="{.metadata.uid}{'\n'}"`;
  sie ist Präfix im Bucket/Share.
- Policy k10-disaster-recovery-policy: Doku-Beispiel "Quick DR (Local Catalog Snapshot) – Default" fast wörtlich
  (Retention in Flow-Schreibweise). Varianten: Exported Catalog Snapshot = zusätzlich export-Action mit exportData +
  kdrSnapshotConfiguration.exportCatalogSnapshot: true; No Catalog Snapshot = ohne kdrSnapshotConfiguration.
- Modi: Quick DR seit 8.0.0 Default; Helm kastenDisasterRecovery.quickMode.enabled (false = Legacy, deprecated).
  Local Catalog Snapshot: Storage muss Snapshots UND Restore aus Snapshot können. Lokale RPs/Action-History nur
  wiederherstellbar, wo der Catalog-Snapshot verfügbar ist (in-place). Exported Catalog Snapshot: überall.
  No Catalog Snapshot: nur exportierte RPs + Konfiguration (für reine Generic-Storage-Backup-Umgebungen).
- Quick DR sichert zusätzlich BlueprintBindings, PolicyPresets, TransformSets, Basic User Policies, Multi-Cluster-
  Primary/Secondary, StorageSecurityContext(+Binding); nicht: Reports, ActionPodSpecs, AuditConfig.
- "strongly recommended to use a location profile that supports immutable backups"; "Veeam Repository location
  profiles cannot be used as a destination for KDR backups". "not recommended to run Veeam Kasten without KDR".
- Frequenz-Empfehlung: KDR-Policy so häufig wie die Policy mit dem niedrigsten RPO.
- Modus ändern: KDR deaktivieren und wieder aktivieren; gilt nur für künftige Runs.
- GitOps: Secret NICHT im Klartext in Git (Sealed/External Secrets); Policy kann per GitOps (Thema 4) ausgerollt werden.
- YAML mit Python yaml geparst.
-->
