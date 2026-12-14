---
layout: default
num: '06 · Operator CRs & verification'
meta: 'Topic 6 · BlueprintBindings'
---

<div class="page-label">06 · Operator CRs &amp; verification</div>

# Bind custom resources <span class="accent">too</span><span class="dot">.</span>

````md magic-move
```yaml
# Crunchy PGO: user-managed blueprint instead of the built-in one (deprecated)
apiVersion: config.kio.kasten.io/v1alpha1
kind: BlueprintBinding
metadata: { name: crunchy-pgo, namespace: kasten-io }
spec:
  blueprintRef: { name: crunchy-pgo, namespace: kasten-io }   # name from the blueprint file
  resources:
    matchAll:
    - type:
        operator: In
        values: [{ group: postgres-operator.crunchydata.com, resource: postgresclusters }]
```

```bash
# disable built-in blueprints (K8ssandra, PGO) – cluster-wide
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values \
  --set kanister.managedDataServicesBlueprintsEnabled=false

# binding validated? (DISABLED / STATUS)
kubectl -n kasten-io get blueprintbindings.config.kio.kasten.io -w

# during a backup: which blueprint actually runs?
kubectl -n kasten-io get actionsets.cr.kanister.io -w \
  -o 'custom-columns=NAME:.metadata.name,BLUEPRINT:.spec.actions[*].blueprint'
```
````

<v-clicks>
<ul class="tips">
  <li>Built-in blueprints are deprecated – the dashboard flags affected apps on every policy run</li>
  <li><code>managedDataServicesBlueprintsEnabled=false</code> only once <b>every</b> PGO/K8ssandra app has a binding</li>
  <li>ActionSets disappear after the run – keep <code>-w</code> running during "Run Once", then do a test restore</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (kanister/how-tos/migrate-builtin-blueprints = KB4956, kanister/pgo/logical):
- Built-in blueprints: K8ssandra (CassandraDatacenter), Crunchy PGO (PostgresCluster), RDS PostgreSQL (ConfigMap with
  annotation kanister.kasten.io/rds: rds-postgres) – deprecated, dashboard alert on every policy run.
- Migration: get the blueprint from the Kanister blueprints repo, create it in kasten-io, BlueprintBinding on the
  resource type (K8ssandra/PGO) or on your own label/annotation of the ConfigMaps (RDS – do NOT select on
  kanister.kasten.io/rds, the annotation is removed in the migration step).
- Disable: Helm kanister.managedDataServicesBlueprintsEnabled: false (K8ssandra + PGO, cluster-wide);
  RDS: remove the annotation (`kubectl annotate configmap <name> kanister.kasten.io/rds-`).
  The built-in blueprint CR (k10-pgo-bp-<version>, k10-k8ssandra-bp-<version>) stays → delete manually.
- Verification per docs: `kubectl --namespace=kasten-io get actionsets.cr.kanister.io --watch`, check the blueprint
  reference; restore point contains artifacts of the new blueprint; test restore into a non-prod namespace.
  custom-columns path .spec.actions[*].blueprint checked against kanister pkg/apis/cr/v1alpha1/types.go (ActionSpec.Blueprint).
- ⚠️ verify: blueprint name in the PGO file from the Kanister blueprints repo ("crunchy-pgo" is a placeholder here).
- PGO limits (kanister/pgo/logical): in-place restore only, PGO must be running, Kasten cannot delete pgBackRest restore
  points → set retention in the PostgresCluster; enable manual backups in the PostgresCluster
  (spec.backups.pgbackrest.manual.repoName). Restore: select only the spec artifact postgresclusters.
- helm upgrade with --reuse-values: release name k10 as in topic 1; mind the upgrade rules (max. 4 versions).
-->
