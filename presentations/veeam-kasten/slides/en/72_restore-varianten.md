---
layout: default
num: '07 · Restore variants'
meta: 'Topic 7 · Restore'
---

<div class="page-label">07 · Restore variants</div>

# Not always the <span class="accent">whole app</span><span class="dot">.</span>

````md magic-move
```yaml
spec:                                # partial restore: only ConfigMaps + one PVC
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  filters:
    includeResources:
    - { version: v1, resource: configmaps }
    - { version: v1, resource: persistentvolumeclaims, name: data-db-0 }
    excludeResources:
    - { version: v1, resource: configmaps, name: kube-root-ca.crt }
```

```yaml
spec:                                # data-only: volumes only, in place, workloads stay
  subject: { kind: RestorePoint, name: scheduled-qtkpwv58rd, namespace: shop }
  targetNamespace: shop
  dataOnly: true                     # no filters allowed
```

```yaml
spec:                                # volume clones: PVC next to it, nothing overwritten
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
  <li>Workload in the filter ⇒ its PVCs are <b>not</b> included automatically – add them explicitly</li>
  <li>Data-only checks: workloads exist, same replicas, same volumes – PVCs are deleted and re-created</li>
  <li>Clones are named <code>&lt;pvc&gt;-&lt;timestamp&gt;</code>, label <code>k10.kasten.io/cloned=true</code> – exclude them from policies</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/actions RestoreAction, usage/restore):
- filters.includeResources/excludeResources: GVRN entries (group, version, resource, name) or matchLabels; empty/
  missing fields match everything. Without includeResources: everything; exclude is subtracted afterwards.
  "when a statefulset, deployment, or deploymentconfig is included by includeResources, Veeam Kasten does not
  restore associated PVCs unless the PVC is included". Owner references only kept if resource AND owner are in the filter.
- dataOnly: "only restore the application data to its original location by overwriting existing PVC and re-scaling
  workloads. Must be false if filters are specified." Guardrails (usage/restore): workloads from the restore point
  exist in the target, same replicas, same volumes (number, names); delete-and-restore of the PVCs.
  Typical purpose: put old data under a new app version.
- volumeClones: "restore the application data as a cloned volume without overwriting existing PVC and re-scaling
  workloads. Can be true if filters are specified." PVC name = original + restore point timestamp, no
  automatic mounting, label k10.kasten.io/cloned: "true" → use as policy exclusion, clean up afterwards.
- Snippets show only spec; header as on the previous slide (RestoreAction, metadata.namespace = shop or target).
  Partial restore without targetNamespace → target = namespace of the RestoreAction.
- GitOps-managed apps (restrictions): suspend auto-sync (topic 4), prefer data-only.
- Filter YAML parsed with Python yaml.
-->
