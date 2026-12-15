---
layout: default
num: 'S1 · Resources only'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S1 · Resources only</div>

# Back up, export, restore <span class="accent">side by side</span><span class="dot">.</span>

````md magic-move
```yaml
# 1 · Policy: back up daily, keep 3, export to S3
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: k10-test-backup, namespace: kasten-io }
spec:
  frequency: '@daily'
  retention: { daily: 3 }
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3, namespace: kasten-io }
      exportData: { enabled: true }
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In, values: [k10-test] }
```

```yaml
# 2 · "Run Once" as a manifest – lives in the policy's namespace
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RunAction
metadata:
  generateName: run-k10-test-backup-
  namespace: kasten-io
spec:
  subject:
    apiVersion: config.kio.kasten.io/v1alpha1
    kind: Policy
    name: k10-test-backup
    namespace: kasten-io
```

```bash
# 3 · Run it and check what landed where
kubectl apply -k .                                      # namespace, ConfigMap, Deployment, policy
kubectl create -f 04-runaction.yaml                     # generateName → create, not apply
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w        # → Complete

kubectl get restorepoints -n k10-test --show-labels     # local + exported (exportProfile=s3)
kubectl get storagerepositories -n kasten-io            # created by K10 on the first export
```

```yaml
# 4 · Restore side by side – the action lives in the TARGET namespace
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RestoreAction
metadata:
  generateName: restore-k10-test-
  namespace: k10-test-restore
spec:
  subject:
    apiVersion: apps.kio.kasten.io/v1alpha1
    kind: RestorePoint
    name: ${RESTORE_POINT}
    namespace: k10-test
  targetNamespace: k10-test-restore
```

```bash
# 5 · Pick the restore point, restore, check the marker
kubectl create namespace k10-test-restore
export RESTORE_POINT=$(kubectl get restorepoints -n k10-test \
  -l k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 05-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-test-restore -w   # → Complete

kubectl get deploy,cm -n k10-test-restore
kubectl get cm hello -n k10-test-restore -o jsonpath='{.data.message}'    # original marker
```
````

<v-clicks>
<ul class="tips">
  <li>Without a PVC, K10 exports only the app configuration – export type <code>appConfigOnly</code></li>
  <li>K10 adds <code>migrationToken</code> and <code>receiveString</code> to the policy itself – keep them out of git, or Flux/Argo drift</li>
  <li>"Disaster" instead of "side by side": <code>delete ns k10-test</code>, then <code>targetNamespace: k10-test</code></li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12): backup + export Complete, restore into a new namespace Complete, ConfigMap marker identical.
Manifests: showcase repo kasten/kubernetes-resources-only (01-namespace … 05-restoreaction, kustomization = 01–03).

How to present it:
1. Show the policy (step 1) – no different from topic 04.
2. RunAction = "Run Once" in the dashboard (Policies → k10-test-backup → Run Once), just declarative.
3. Two restore points: one local, one with label k10.kasten.io/exportProfile=s3. Restore from the exported one –
   it also survives losing the namespace/cluster.
4. The RestoreAction lives in the target namespace – that is why the namespace is created first.
5. The marker in the ConfigMap proves the objects came from the backup and were not re-created by hand.

Optional: show the objects in the bucket (mc ls --recursive <alias>/<bucket>/k10/ | head).
Cleanup: kubectl delete ns k10-test-restore; kubectl delete -k .
Restore points / exported data expire with the retention (or delete them in the dashboard).
-->
