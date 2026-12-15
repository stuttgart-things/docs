---
layout: default
num: '07 · RestoreAction'
meta: 'Topic 7 · Restore'
---

<div class="page-label">07 · RestoreAction</div>

# Restore as an <span class="accent">API call</span><span class="dot">.</span>

````md magic-move
```bash
# restore points of the app – newest last
kubectl get restorepoints.apps.kio.kasten.io -n shop --sort-by=.metadata.creationTimestamp

# exported only (backup in the profile) – local snapshots are separate restore points
kubectl get restorepoints.apps.kio.kasten.io -n shop -l k10.kasten.io/exportProfile

# optional – otherwise Kasten creates the target namespace (with the source's labels)
kubectl create namespace shop-restore
```

```yaml
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RestoreAction
metadata:
  generateName: restore-shop-
  namespace: shop-restore            # = target namespace
spec:
  subject:
    kind: RestorePoint
    name: scheduled-qtkpwv58rd
    namespace: shop                  # where the restore point lives
  targetNamespace: shop-restore
  overwriteExisting: false
```

```bash
kubectl create -f restore-shop.yaml

kubectl get restoreactions.actions.kio.kasten.io -n shop-restore -w \
  -o custom-columns=NAME:.metadata.name,STATE:.status.state

# phases & volume operations (download, format, StorageClass)
kubectl get --raw /apis/actions.kio.kasten.io/v1alpha1/namespaces/shop-restore/restoreactions/<name>/details \
  | jq '.status.actionDetails.phases'
```
````

<v-clicks>
<ul class="tips">
  <li>Workloads are <b>always</b> restored, ServiceAccounts &amp; cluster-scoped resources only if missing</li>
  <li>Everything else stays as it is – unless <code>overwriteExisting: true</code> (immutable Secrets/ConfigMaps too)</li>
  <li>Deleting a RestoreAction leaves the restore point untouched – clean up any time</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/actions RestoreAction, api/restorepoints, usage/restore, usage/restorefiles):
- RestoreAction actions.kio.kasten.io/v1alpha1; metadata.namespace = target namespace; spec.subject {kind: RestorePoint,
  name, namespace}; targetNamespace ("will be REMOVED shortly … controlled by the namespace in which the RestoreAction
  resource is created") – the docs example still sets it, so it is set here too.
- Further fields: overwriteExisting, dataOnly, volumeClones, filters, transforms, pointInTime (Kanister PITR only),
  skipWaitForWorkloadReady, artifactOverrideProfile (if restore points were copied/moved), hooks.
- Status: .status.state (docs: jsonpath "{.status.state}"), details subresource with .status.actionDetails.phases[]
  incl. volumeOperations (operation Download, dataFormat, driver, storageClass). The docs use `yq -y`, jq here (JSON).
- Exported restore points via label k10.kasten.io/exportProfile (usage/restorefiles); further labels:
  k10.kasten.io/appName, appNamespace, appType (namespace | virtualMachine).
- overwriteExisting semantics from usage/restore: workloads always restored; ServiceAccounts & non-namespaced only when
  missing; other existing objects stay without the flag; with the flag also immutable Secrets/ConfigMaps (re-create).
- Restore point "scheduled-qtkpwv58rd" is an example name (policy runs create scheduled-*).
- App deleted? The RestorePointContent (cluster-scoped) remains; create a new RestorePoint with spec.restorePointContentRef
  in the target namespace → then as above.
- Optionally run a ValidateAction before the restore (verifyFilesPercent 100 = full data scan, 0 = metadata only, failFast).
- Verified in the test cluster (K10 9.0.12, 2026-12-15): the target namespace does NOT have to exist – the RestoreAction can be created via kubectl in a
  missing namespace, Kasten creates it (phase-lifecycle step 1) and copies the source namespace's labels
  (incl. policy selector labels like backup: hourly → the clone falls under the same policy).
-->
