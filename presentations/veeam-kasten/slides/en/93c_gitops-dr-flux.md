---
layout: default
num: '09 · DR with Flux'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Flux</div>

# <span class="accent">Healthy</span> first, then restore<span class="dot">.</span>

````md magic-move
```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: shop-app, namespace: flux-system }
spec:
  interval: 10m
  path: ./apps/shop                  # app with empty DB
  sourceRef: { kind: GitRepository, name: flux-system }
  prune: true
  wait: true                         # wait for health of all objects
  timeout: 10m
---
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: shop-dr-restore, namespace: flux-system }   # DR overlay only
spec:
  dependsOn: [{ name: shop-app }]
  interval: 1h
  path: ./dr/shop                    # ServiceAccount + RBAC + restore job
  sourceRef: { kind: GitRepository, name: flux-system }
  wait: true                         # job must finish successfully
  timeout: 30m
```
```bash
# dr/shop/restore-latest.sh – runs as a Job in namespace shop
RP=$(kubectl get restorepoints.apps.kio.kasten.io -n shop -l k10.kasten.io/exportProfile \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1:].metadata.name}')
ACTION=$(kubectl create -o name -f - <<EOF
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RestoreAction
metadata: { generateName: dr-shop-, namespace: shop }
spec:
  subject: { kind: RestorePoint, name: ${RP}, namespace: shop }
  targetNamespace: shop
  dataOnly: true
EOF
)
kubectl wait -n shop "${ACTION}" --for=jsonpath='{.status.state}'=Complete --timeout=25m
```
````

<v-clicks>
<ul class="tips">
  <li><code>dependsOn</code> couples in time: the restore only starts once <code>shop-app</code> is Ready</li>
  <li>RestorePoint names change with every run → the job looks up the latest one, never a fixed name in Git</li>
</ul>
</v-clicks>

<!--
Git layout (example):
  clusters/prod/      → shop-app only
  clusters/dr/        → shop-app + shop-dr-restore (DR overlay; not active in normal operation)
So the RestoreAction is not a permanent state: it is created once, when the DR cluster is bootstrapped.

- Flux Kustomization v1: dependsOn, wait (health of all applied objects, incl. Jobs → Complete), timeout.
- Job: own image with sh + kubectl, restartPolicy: Never, backoffLimit: 0. The ServiceAccount needs
  get/list restorepoints (apps.kio.kasten.io) and create/get restoreactions (actions.kio.kasten.io) in the namespace
  – e.g. a RoleBinding to the Kasten ClusterRole k10-basic. ⚠️ verify: permissions of k10-basic in the test cluster
  (kubectl auth can-i --as=system:serviceaccount:shop:kasten-restore create restoreactions.actions.kio.kasten.io -n shop).
- In the DR cluster the RestorePoints come from the import (import policy, previous slide) – label k10.kasten.io/exportProfile
  filters exported states. ⚠️ verify: labels of imported RestorePoints.
- kubectl wait with jsonpath on aggregated APIs: state values Pending, Running, Complete, Failed.
  Also catch the failure case (Failed), otherwise the job waits until the timeout.
- Then data verification (count rows, newest entry) as a separate job → Topic 10.
-->
