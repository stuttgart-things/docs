---
layout: default
num: '09 · Kasten DR'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · Kasten DR</div>

# Kasten protects <span class="accent">itself</span><span class="dot">.</span>

````md magic-move
```bash
# Passphrase for KDR encryption (AES-256-GCM) – store it outside the cluster!
kubectl create secret generic k10-dr-secret -n kasten-io --from-literal key='<PASSPHRASE>'

# Cluster ID = UID of the default namespace – needed for every restore
kubectl get namespace default -o jsonpath='{.metadata.uid}{"\n"}'
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: k10-disaster-recovery-policy, namespace: kasten-io }
spec:
  frequency: '@hourly'               # as often as the policy with the smallest RPO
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
    takeLocalCatalogSnapshot: true   # Quick DR (Local Catalog Snapshot), default
```
````

<v-clicks>
<ul class="tips">
  <li>Without <b>cluster ID + passphrase + profile access</b> outside the cluster, the catalog is lost</li>
  <li>Immutable profile recommended – a Veeam Repository is not allowed as KDR target</li>
  <li>Quick DR (default since 8.0): local snapshot usable in-place only – <code>exportCatalogSnapshot</code> for other clusters</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/dr):
- CLI: `kubectl create secret generic k10-dr-secret --namespace kasten-io --from-literal key=<PASSPHRASE>`; alternatively
  source=vault|aws|azure with additional keys. Cluster ID: `kubectl get namespace default -o jsonpath="{.metadata.uid}{'\n'}"`;
  it is the prefix in the bucket/share.
- Policy k10-disaster-recovery-policy: docs example "Quick DR (Local Catalog Snapshot) – Default" almost verbatim
  (retention in flow style). Variants: Exported Catalog Snapshot = additional export action with exportData +
  kdrSnapshotConfiguration.exportCatalogSnapshot: true; No Catalog Snapshot = without kdrSnapshotConfiguration.
- Modes: Quick DR default since 8.0.0; Helm kastenDisasterRecovery.quickMode.enabled (false = Legacy, deprecated).
  Local Catalog Snapshot: storage must support snapshots AND restore from snapshot. Local RPs/action history only
  recoverable where the catalog snapshot is available (in-place). Exported Catalog Snapshot: anywhere.
  No Catalog Snapshot: only exported RPs + configuration (for generic-storage-backup-only environments).
- Quick DR additionally protects BlueprintBindings, PolicyPresets, TransformSets, Basic User Policies, Multi-Cluster
  primary/secondary, StorageSecurityContext(+Binding); not: Reports, ActionPodSpecs, AuditConfig.
- "strongly recommended to use a location profile that supports immutable backups"; "Veeam Repository location
  profiles cannot be used as a destination for KDR backups". "not recommended to run Veeam Kasten without KDR".
- Frequency recommendation: KDR policy as frequent as the policy with the lowest RPO.
- Changing the mode: disable and re-enable KDR; applies to future runs only.
- GitOps: do NOT put the secret into Git in plain text (Sealed/External Secrets); policy can be rolled out via GitOps (topic 4).
- YAML parsed with Python yaml.
-->
