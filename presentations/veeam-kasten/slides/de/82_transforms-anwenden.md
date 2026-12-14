---
layout: default
num: '08 · Transforms anwenden'
meta: 'Thema 8 · Transforms'
---

<div class="page-label">08 · Transforms anwenden</div>

# Set plus <span class="accent">Sonderfall</span><span class="dot">.</span>

```yaml {1-9|10-12|13-18}
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RestoreAction
metadata:
  generateName: restore-shop-
  namespace: shop-dr
spec:
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  targetNamespace: shop-dr
  transforms:
  - transformSetRef: { name: migrate-to-dr, namespace: kasten-io }
    name: migrateToDr
    json: []                         # leer, wenn ein Set referenziert wird
  - subject: { group: apps, resource: deployments }
    name: scaleToZero                # Kopie startet gestoppt
    json:
    - op: replace
      path: /spec/replicas
      value: 0
```

<v-clicks>
<ul class="tips">
  <li>Reihenfolge zählt: Transforms laufen in Listenreihenfolge, Operationen im Dokument nacheinander</li>
  <li><code>test</code> fehlgeschlagen ⇒ Rest des Dokuments übersprungen · jeder andere Fehler ⇒ Restore failed</li>
  <li>PVC-Größe lässt sich nicht per Transform ändern – Owner References gehen bei <code>generateName</code> verloren</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/transformsets "Using a TransformSet", api/actions RestoreAction, api/transforms):
- RestoreAction.spec.transforms[]: inline (subject, name, json) oder transformSetRef {name, namespace}; Doku-Beispiel
  mit Set: `- json: []` + transformSetRef ("It can be an empty array if the transform references a transform set").
  name ist im RestoreAction-Schema optional; hier gesetzt für lesbare Fehlermeldungen.
- Reihenfolge: "Transforms on a resource are guaranteed to be applied in the order specified in the restore action."
- Fehlerverhalten: test-Fehler ⇒ nächster Transform-Dokument; andere Fehler ⇒ Restore schlägt fehl.
- scaleToZero: Clone startet ohne laufende Pods (z. B. Testrestore ohne Seiteneffekte auf externe Systeme).
  Alternativ skipWaitForWorkloadReady: true, wenn Workloads absichtlich nicht ready werden.
- Grenzen (usage/restore): PVC-Größe nicht per Transform; Allowed Topologies nur eine Zone; Owner References bei
  generateName-Umbenennung verloren.
- Dieselben transforms gibt es in Import-Policies unter restoreParameters (api/policies) – Thema 9 (DR).
- YAML mit Python yaml geparst.
-->
