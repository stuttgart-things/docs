---
layout: default
num: '06 · Operator-CRs & Kontrolle'
meta: 'Thema 6 · BlueprintBindings'
---

<div class="page-label">06 · Operator-CRs &amp; Kontrolle</div>

# Auch Custom Resources <span class="accent">binden</span><span class="dot">.</span>

````md magic-move
```yaml
# Crunchy PGO: User-managed Blueprint statt eingebautem (deprecated)
apiVersion: config.kio.kasten.io/v1alpha1
kind: BlueprintBinding
metadata: { name: crunchy-pgo, namespace: kasten-io }
spec:
  blueprintRef: { name: crunchy-pgo, namespace: kasten-io }   # Name aus der Blueprint-Datei
  resources:
    matchAll:
    - type:
        operator: In
        values: [{ group: postgres-operator.crunchydata.com, resource: postgresclusters }]
```

```bash
# Eingebaute Blueprints (K8ssandra, PGO) abschalten – gilt clusterweit
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values \
  --set kanister.managedDataServicesBlueprintsEnabled=false

# Binding validiert? (DISABLED / STATUS)
kubectl -n kasten-io get blueprintbindings.config.kio.kasten.io -w

# Während eines Backups: welcher Blueprint läuft wirklich?
kubectl -n kasten-io get actionsets.cr.kanister.io -w \
  -o 'custom-columns=NAME:.metadata.name,BLUEPRINT:.spec.actions[*].blueprint'
```
````

<v-clicks>
<ul class="tips">
  <li>Eingebaute Blueprints sind deprecated – Dashboard meldet betroffene Apps bei jedem Policy-Run</li>
  <li><code>managedDataServicesBlueprintsEnabled=false</code> erst, wenn <b>jede</b> PGO-/K8ssandra-App ein Binding hat</li>
  <li>ActionSets verschwinden nach dem Run – <code>-w</code> während „Run Once“ laufen lassen, danach Test-Restore</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (kanister/how-tos/migrate-builtin-blueprints = KB4956, kanister/pgo/logical):
- Eingebaute Blueprints: K8ssandra (CassandraDatacenter), Crunchy PGO (PostgresCluster), RDS PostgreSQL (ConfigMap mit
  Annotation kanister.kasten.io/rds: rds-postgres) – deprecated, Alert im Dashboard bei jedem Policy-Run.
- Migration: Blueprint aus dem Kanister-Blueprints-Repo laden, in kasten-io anlegen, BlueprintBinding auf den
  Ressourcentyp (K8ssandra/PGO) bzw. auf ein eigenes Label/Annotation der ConfigMaps (RDS – NICHT auf
  kanister.kasten.io/rds selektieren, die Annotation wird im Migrationsschritt entfernt).
- Abschalten: Helm kanister.managedDataServicesBlueprintsEnabled: false (K8ssandra + PGO, clusterweit);
  RDS: Annotation entfernen (`kubectl annotate configmap <name> kanister.kasten.io/rds-`).
  Built-in-Blueprint-CR (k10-pgo-bp-<version>, k10-k8ssandra-bp-<version>) bleibt liegen → manuell löschen.
- Verifikation laut Doku: `kubectl --namespace=kasten-io get actionsets.cr.kanister.io --watch`, Blueprint-Referenz
  prüfen; Restore Point enthält Artefakte des neuen Blueprints; Test-Restore in Nicht-Prod-Namespace.
  custom-columns-Pfad .spec.actions[*].blueprint gegen kanister pkg/apis/cr/v1alpha1/types.go (ActionSpec.Blueprint) geprüft.
- ⚠️ prüfen: Blueprint-Name in der PGO-Datei aus dem Kanister-Blueprints-Repo (hier "crunchy-pgo" als Platzhalter).
- PGO-Limits (kanister/pgo/logical): nur In-place-Restore, PGO muss laufen, Kasten kann pgBackRest-Restore-Points
  nicht löschen → Retention im PostgresCluster setzen; Manual Backups im PostgresCluster aktivieren
  (spec.backups.pgbackrest.manual.repoName). Restore: nur Spec-Artefakt postgresclusters wählen.
- helm upgrade mit --reuse-values: Release-Name k10 wie in Thema 1; Upgrade-Regeln (max. 4 Versionen) beachten.
-->
