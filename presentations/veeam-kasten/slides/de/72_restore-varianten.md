---
layout: default
num: '07 · Restore-Varianten'
meta: 'Thema 7 · Restore'
---

<div class="page-label">07 · Restore-Varianten</div>

# Nicht immer die <span class="accent">ganze App</span><span class="dot">.</span>

````md magic-move
```yaml
spec:                                # Teil-Restore: nur ConfigMaps + ein PVC
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  filters:
    includeResources:
    - { version: v1, resource: configmaps }
    - { version: v1, resource: persistentvolumeclaims, name: data-db-0 }
    excludeResources:
    - { version: v1, resource: configmaps, name: kube-root-ca.crt }
```

```yaml
spec:                                # Data-only: nur Volumes, in-place, Workloads bleiben
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  targetNamespace: shop
  dataOnly: true                     # keine filters erlaubt
```

```yaml
spec:                                # Volume-Clones: PVC daneben legen, nichts überschreiben
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  targetNamespace: shop
  volumeClones: true
  filters:
    includeResources:
    - { version: v1, resource: persistentvolumeclaims, name: data-db-0 }
```
````

<v-clicks>
<ul class="tips">
  <li>Workload im Filter ⇒ PVCs kommen <b>nicht</b> automatisch mit – explizit aufnehmen</li>
  <li>Data-only prüft: Workloads existieren, gleiche Replicas, gleiche Volumes – PVCs werden gelöscht und neu erstellt</li>
  <li>Clones heißen <code>&lt;pvc&gt;-&lt;timestamp&gt;</code>, Label <code>k10.kasten.io/cloned=true</code> – aus Policies ausschließen</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/actions RestoreAction, usage/restore):
- filters.includeResources/excludeResources: GVRN-Einträge (group, version, resource, name) oder matchLabels; leere/
  fehlende Felder matchen alles. Ohne includeResources: alles; exclude wird danach abgezogen.
  "when a statefulset, deployment, or deploymentconfig is included by includeResources, Veeam Kasten does not
  restore associated PVCs unless the PVC is included". Owner References nur erhalten, wenn Ressource UND Owner im Filter.
- dataOnly: "only restore the application data to its original location by overwriting existing PVC and re-scaling
  workloads. Must be false if filters are specified." Guardrails (usage/restore): Workloads aus dem Restore Point
  existieren im Ziel, gleiche Replicas, gleiche Volumes (Anzahl, Namen); delete-and-restore der PVCs.
  Typischer Zweck: alte Daten unter neue App-Version legen.
- volumeClones: "restore the application data as a cloned volume without overwriting existing PVC and re-scaling
  workloads. Can be true if filters are specified." PVC-Name = Original + Zeitstempel des Restore Points, kein
  automatisches Mounten, Label k10.kasten.io/cloned: "true" → als Policy-Exclusion nutzen, danach aufräumen.
- Snippets zeigen nur spec; Kopf wie auf der vorigen Folie (RestoreAction, metadata.namespace = shop bzw. Ziel).
  Teil-Restore ohne targetNamespace → Ziel = Namespace der RestoreAction.
- GitOps-verwaltete Apps (restrictions): Auto-Sync aussetzen (Thema 4), Data-only bevorzugen.
- Filter-YAML mit Python yaml geparst.
-->
