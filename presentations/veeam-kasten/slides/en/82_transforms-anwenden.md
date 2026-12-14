---
layout: default
num: '08 · Applying transforms'
meta: 'Topic 8 · Transforms'
---

<div class="page-label">08 · Applying transforms</div>

# Set plus <span class="accent">special case</span><span class="dot">.</span>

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
    json: []                         # empty when a set is referenced
  - subject: { group: apps, resource: deployments }
    name: scaleToZero                # copy starts stopped
    json:
    - op: replace
      path: /spec/replicas
      value: 0
```

<v-clicks>
<ul class="tips">
  <li>Order matters: transforms run in list order, operations within a document one after another</li>
  <li><code>test</code> failed ⇒ rest of the document skipped · any other error ⇒ restore failed</li>
  <li>PVC size cannot be changed via transform – owner references are lost with <code>generateName</code></li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/transformsets "Using a TransformSet", api/actions RestoreAction, api/transforms):
- RestoreAction.spec.transforms[]: inline (subject, name, json) or transformSetRef {name, namespace}; docs example
  with a set: `- json: []` + transformSetRef ("It can be an empty array if the transform references a transform set").
  name is optional in the RestoreAction schema; set here for readable error messages.
- Order: "Transforms on a resource are guaranteed to be applied in the order specified in the restore action."
- Error behaviour: test failure ⇒ next transform document; other errors ⇒ restore fails.
- scaleToZero: clone starts without running pods (e.g. test restore without side effects on external systems).
  Alternatively skipWaitForWorkloadReady: true if workloads intentionally don't become ready.
- Limits (usage/restore): PVC size not via transform; allowed topologies only one zone; owner references lost on
  generateName renaming.
- The same transforms exist in import policies under restoreParameters (api/policies) – topic 9 (DR).
- YAML parsed with Python yaml.
-->
