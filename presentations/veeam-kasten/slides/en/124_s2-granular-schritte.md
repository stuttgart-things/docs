---
layout: default
num: 'S2 · Step by step'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S2 · Step by step</div>

# Three incidents, three <span class="accent">filters</span><span class="dot">.</span>

````md magic-move
```bash
# 1 · App + policy (export WITH volume data), back up once
kubectl apply -k .
kubectl -n k10-granular-test logs deploy/writer          # created-at + sha256 – note it!
kubectl create -f 04-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w        # → Complete

export RESTORE_POINT=$(kubectl get restorepoints -n k10-granular-test \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[0].metadata.name}')
```

```bash
# 2 · Demo 1: config broken + new file → only the ConfigMap back
kubectl -n k10-granular-test patch cm app-config --type merge \
  -p '{"data":{"marker":"BROKEN -- typo in prod config"}}'
kubectl -n k10-granular-test exec deploy/writer -- sh -c 'echo "order 4711" > /data/orders-after-backup.txt'

envsubst < 05-restore-configmap-only.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-granular-test -w   # → Complete

kubectl -n k10-granular-test get cm app-config -o jsonpath='{.data.marker}'  # original
kubectl -n k10-granular-test exec deploy/writer -- ls /data                 # new file still there
kubectl -n k10-granular-test rollout restart deploy/web                     # env is only read on restart
```

```bash
# 3 · Demo 2: data gone + intended config change → only the PVC back
kubectl -n k10-granular-test exec deploy/writer -- rm /data/customers.db
kubectl -n k10-granular-test patch cm app-config --type merge \
  -p '{"data":{"marker":"v2 -- intended change after the backup"}}'

envsubst < 06-restore-pvc-only.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-granular-test -w   # → Complete

kubectl -n k10-granular-test exec deploy/writer -- sha256sum /data/customers.db   # same as in step 1
kubectl -n k10-granular-test get cm app-config -o jsonpath='{.data.marker}'       # stays v2
```

```bash
# 4 · Demo 3: namespace deleted → RestorePoint from the export, then everything back
kubectl delete ns k10-granular-test
kubectl create namespace k10-granular-test
export RESTORE_POINT_CONTENT=$(kubectl get restorepointcontents \
  -l k10.kasten.io/appName=k10-granular-test,k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 07-restorepoint-from-content.yaml | kubectl create -f -   # RP "before-delete"
kubectl create -f 08-restore-namespace.yaml
kubectl get restoreactions.actions.kio.kasten.io -n k10-granular-test -w   # → Complete

kubectl -n k10-granular-test exec deploy/writer -- sha256sum /data/customers.db
```

```yaml
# 07-restorepoint-from-content.yaml – the bridge after "delete ns"
apiVersion: apps.kio.kasten.io/v1alpha1
kind: RestorePoint
metadata:
  name: before-delete
  namespace: k10-granular-test
spec:
  restorePointContentRef:
    name: ${RESTORE_POINT_CONTENT}     # cluster-scoped, survives the namespace
```
````

<v-clicks>
<ul class="tips">
  <li><code>spec.restorePointContentName</code> in the RestoreAction is in the docs, 9.0.12 rejects it – create a RestorePoint first</li>
  <li>A restore does not restart pods: values from <code>env</code> apply only after <code>rollout restart</code></li>
  <li>Dashboard path for demo 3: <i>Applications → Removed → k10-granular-test → Restore</i></li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12):
- Backup + export with volume data to Profile s3: Complete.
- Demo 1: ConfigMap only, overwriteExisting → original config, pods not restarted, orders-after-backup.txt stays.
- Demo 2: PVC only → PVC re-created, writer scaled down/up by K10, sha256 identical, config v2 and web untouched.
  Note: orders-after-backup.txt from demo 1 is gone afterwards – the whole volume goes back to the restore point.
- Demo 3: Deployments, Service, ConfigMap, Secret, PVC back; created-at and sha256 as in step 1.

Step 1: items[0] after sorting = oldest restore point; right after the first run there is only one point in time
(local + exported). With several runs, pick deliberately.

Verified by test: unknown field "restorePointContentName" in RestoreActionSpec with K10 9.0.12.
-->
