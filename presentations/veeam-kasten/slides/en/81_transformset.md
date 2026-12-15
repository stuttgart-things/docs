---
layout: default
num: '08 · TransformSet'
meta: 'Topic 8 · Transforms'
---

<div class="page-label">08 · TransformSet</div>

# Moving means <span class="accent">rewriting</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: TransformSet
metadata: { name: migrate-to-dr, namespace: kasten-io }
spec:
  comment: Restore in the DR cluster – StorageClass, registry, routes
  transforms:
  - subject: { resource: persistentvolumeclaims }
    name: replaceStorageClassName
    json:
    - op: replace
      path: /spec/storageClassName
      regex: ^ocs-storagecluster-ceph-rbd$
      value: ceph-rbd-dr
```

```yaml
  - subject: { group: apps }         # Deployments, StatefulSets, DaemonSets
    name: rewriteRegistry
    json:
    - op: replace
      path: /spec/template/spec/containers/*/image
      regex: ^registry\.prod\.example\.com/(.*)$
      value: registry.dr.example.com/$1
```

```yaml
  - subject: { group: route.openshift.io, resource: routes }
    name: rewriteRouteHost
    json:
    - op: test                       # only routes with a host set
      path: /spec/host
    - op: replace
      path: /spec/host
      regex: ^(.*)\.apps\.prod\.example\.com$
      value: $1.apps.dr.example.com
```
````

<v-clicks>
<ul class="tips">
  <li><code>replace</code> with <code>regex</code> only changes matching values – everything else stays untouched</li>
  <li>Path wildcards: <code>*</code> = one level, <code>**</code> = any depth; <code>$1</code> = capture group (RE2)</li>
  <li><Ocp /> Routes carry the cluster hostname – without a transform the restore points to the old cluster</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/transformsets, api/transforms):
- TransformSet config.kio.kasten.io/v1alpha1 in the Kasten namespace; spec.comment (optional), spec.transforms (required).
  Invalid if empty or if one transform is invalid. Status: `kubectl get transformsets.config.kio.kasten.io -n kasten-io -w`.
- Transform: subject {group, version, resource, name} – empty fields match everything, at least one field set;
  name required; json = list of operations test/add/remove/copy/move/replace (path absolute, from for copy/move).
- Step 1 = docs example replaceStorageClassName (there ssd → gp2), here with ODF class names.
- replace + regex + value: only string elements matching regex are replaced; capture groups via $N.
  Regex syntax RE2. Wildcards: * one level, ** several levels; reference groups $N in copy/move target paths.
- test without value/regex = element exists. If test fails, the rest of THIS transform document is skipped,
  the next one continues. Other errors (e.g. replace on a non-existent path) ⇒ restore fails.
  Hence test before replace for optional fields (a Route without spec.host gets a generated host).
- Verified in the test cluster (K10 9.0.12, 2026-12-15): subject with group only (apps), without resource, is valid and applies to Deployments (image rewritten).
- Verified in the test cluster (K10 9.0.12, 2026-12-15): replace with a wildcard path without a match (/spec/template/spec/containers/*/workingDir, unset) is
  skipped without error – the restore completes. In RestoreAction.spec.transforms a transformSetRef also needs json: [].
- Limits (usage/restore): changing the PVC size via transform is not supported; owner references are lost
  if a transform changes the name to generateName.
- Dashboard: Transform Sets page with "Test operation"/"Test all operations" against sample resources and import from
  other TransformSets.
-->
