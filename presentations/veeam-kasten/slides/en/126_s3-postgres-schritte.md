---
layout: default
num: 'S3 · Step by step'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S3 · Step by step</div>

# Dump, <span class="accent">DROP TABLE</span>, back<span class="dot">.</span>

````md magic-move
```bash
# 1 · Postgres + Blueprint + policy, create test data
kubectl apply -f 01-namespace.yaml
kubectl -n k10-pg-test create secret generic pg-demo \
  --from-literal=postgres-password="$(openssl rand -hex 16)"
kubectl apply -k .                                     # StatefulSet, Blueprint, Policy
kubectl -n k10-pg-test rollout status sts/pg-demo

kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres \
  -c "CREATE TABLE phonebook(phone VARCHAR(32), firstname VARCHAR(32), lastname VARCHAR(32));" \
  -c "INSERT INTO phonebook VALUES ('+49 711 123456','Erika','Mustermann');"
```

```bash
# 2 · Back up – and check that it is a dump, not a snapshot
kubectl create -f 05-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w          # → Complete
kubectl get volumesnapshots -n k10-pg-test                             # empty!

RP=$(kubectl get restorepoints -n k10-pg-test -l '!k10.kasten.io/exportProfile' \
  -o jsonpath='{.items[0].metadata.name}')
kubectl get --raw "/apis/apps.kio.kasten.io/v1alpha1/namespaces/k10-pg-test/restorepoints/$RP/details" \
  | jq '.status.restorePointDetails.artifacts[] | select(.meta.kanister) | .meta.kanister.name'
# "pgBackup"
```

```bash
# 3 · Demo 1: DROP TABLE → in-place restore from the local restore point
kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "DROP TABLE phonebook;"

export RESTORE_POINT=$(kubectl get restorepoints -n k10-pg-test -l '!k10.kasten.io/exportProfile' \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-pg-test -w     # → Complete

kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "SELECT * FROM phonebook;"
```

```bash
# 4 · Demo 2: namespace gone → RestorePoint from the export → restore
kubectl delete ns k10-pg-test && kubectl create namespace k10-pg-test
export RESTORE_POINT_CONTENT=$(kubectl get restorepointcontents \
  -l k10.kasten.io/appName=k10-pg-test,k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 07-restorepoint-from-content.yaml | kubectl create -f -
export RESTORE_POINT=before-delete
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-pg-test -w     # → Complete

kubectl -n k10-pg-test logs pg-demo-0 | head -2        # initdb ran: the PVC was empty
kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "SELECT * FROM phonebook;"
```
````

<v-clicks>
<ul class="tips">
  <li>Secret <code>pg-demo</code> via <code>kubectl create</code>, not in git – the Blueprint reads the password from it</li>
  <li>Restore order: K10 creates Secret, StatefulSet, PVC, waits for <i>ready</i>, then runs <code>kando pull | psql</code></li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12, PostgreSQL 17.12). Both demos Complete.
Manifests: showcase repo kasten/postgres-blueprint (01-namespace, 02-postgres, 03-blueprint, 04-policy, 05-runaction,
06-restoreaction, 07-restorepoint-from-content; kustomization = 01–04).

Test data in the repo README: table with three rows and an address column; shortened on the slide.

Step 2: the /details subresource shows the restore point's artifacts; Kanister artifact pgBackup,
type KandoKopiaSnapshot (Kopia snapshot of backup.sql in Profile s3).

Demo 2: after delete ns the local restore point is no option – RestorePoints die with the namespace.
Hence the route via the export's RestorePointContent (as in S2 demo 3).
The Blueprint waits with pg_isready until the restarted Postgres accepts connections.

Cleanup: kubectl delete ns k10-pg-test; kubectl delete -f 04-policy.yaml -f 03-blueprint.yaml
-->
