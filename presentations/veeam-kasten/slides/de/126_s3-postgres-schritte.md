---
layout: default
num: 'S3 · Schritt für Schritt'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S3 · Schritt für Schritt</div>

# Dump, <span class="accent">DROP TABLE</span>, zurück<span class="dot">.</span>

````md magic-move
```bash
# 1 · Postgres + Blueprint + Policy, Testdaten anlegen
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
# 2 · Sichern – und nachsehen, dass es ein Dump ist, kein Snapshot
kubectl create -f 05-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w          # → Complete
kubectl get volumesnapshots -n k10-pg-test                             # leer!

RP=$(kubectl get restorepoints -n k10-pg-test -l '!k10.kasten.io/exportProfile' \
  -o jsonpath='{.items[0].metadata.name}')
kubectl get --raw "/apis/apps.kio.kasten.io/v1alpha1/namespaces/k10-pg-test/restorepoints/$RP/details" \
  | jq '.status.restorePointDetails.artifacts[] | select(.meta.kanister) | .meta.kanister.name'
# "pgBackup"
```

```bash
# 3 · Demo 1: DROP TABLE → In-place-Restore aus dem lokalen Restore Point
kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "DROP TABLE phonebook;"

export RESTORE_POINT=$(kubectl get restorepoints -n k10-pg-test -l '!k10.kasten.io/exportProfile' \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-pg-test -w     # → Complete

kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "SELECT * FROM phonebook;"
```

```bash
# 4 · Demo 2: Namespace weg → RestorePoint aus dem Export → Restore
kubectl delete ns k10-pg-test && kubectl create namespace k10-pg-test
export RESTORE_POINT_CONTENT=$(kubectl get restorepointcontents \
  -l k10.kasten.io/appName=k10-pg-test,k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 07-restorepoint-from-content.yaml | kubectl create -f -
export RESTORE_POINT=before-delete
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-pg-test -w     # → Complete

kubectl -n k10-pg-test logs pg-demo-0 | head -2        # initdb lief: der PVC war leer
kubectl -n k10-pg-test exec pg-demo-0 -- psql -U postgres -c "SELECT * FROM phonebook;"
```
````

<v-clicks>
<ul class="tips">
  <li>Secret <code>pg-demo</code> per <code>kubectl create</code>, nicht ins Git – der Blueprint liest das Passwort daraus</li>
  <li>Restore-Reihenfolge: K10 legt Secret, StatefulSet, PVC an, wartet auf <i>ready</i>, dann läuft <code>kando pull | psql</code></li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12, PostgreSQL 17.12). Beide Demos Complete.
Manifeste: showcase-Repo kasten/postgres-blueprint (01-namespace, 02-postgres, 03-blueprint, 04-policy, 05-runaction,
06-restoreaction, 07-restorepoint-from-content; kustomization = 01–04).

Testdaten im Repo-README: Tabelle mit drei Zeilen und address-Spalte; auf der Folie gekürzt.

Schritt 2: Der /details-Subresource-Aufruf zeigt die Artefakte des Restore Points; Kanister-Artefakt pgBackup,
Typ KandoKopiaSnapshot (Kopia-Snapshot von backup.sql im Profile s3).

Demo 2: Aus dem lokalen Restore Point geht es nach delete ns nicht mehr – die RestorePoints sterben mit dem Namespace.
Deshalb der Weg über die RestorePointContent des Exports (wie S2 Demo 3).
Der Blueprint wartet mit pg_isready, bis der neu gestartete Postgres Verbindungen annimmt.

Aufräumen: kubectl delete ns k10-pg-test; kubectl delete -f 04-policy.yaml -f 03-blueprint.yaml
-->
