---
layout: default
num: 'S2 · Schritt für Schritt'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S2 · Schritt für Schritt</div>

# Drei Vorfälle, drei <span class="accent">Filter</span><span class="dot">.</span>

````md magic-move
```bash
# 1 · App + Policy (Export MIT Volume-Daten), einmal sichern
kubectl apply -k .
kubectl -n k10-granular-test logs deploy/writer          # created-at + sha256 – notieren!
kubectl create -f 04-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w        # → Complete

export RESTORE_POINT=$(kubectl get restorepoints -n k10-granular-test \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[0].metadata.name}')
```

```bash
# 2 · Demo 1: Config kaputt + neue Datei → nur die ConfigMap zurück
kubectl -n k10-granular-test patch cm app-config --type merge \
  -p '{"data":{"marker":"BROKEN -- typo in prod config"}}'
kubectl -n k10-granular-test exec deploy/writer -- sh -c 'echo "order 4711" > /data/orders-after-backup.txt'

envsubst < 05-restore-configmap-only.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-granular-test -w   # → Complete

kubectl -n k10-granular-test get cm app-config -o jsonpath='{.data.marker}'  # Original
kubectl -n k10-granular-test exec deploy/writer -- ls /data                 # neue Datei noch da
kubectl -n k10-granular-test rollout restart deploy/web                     # env liest erst der Neustart
```

```bash
# 3 · Demo 2: Daten weg + gewollte Config-Änderung → nur den PVC zurück
kubectl -n k10-granular-test exec deploy/writer -- rm /data/customers.db
kubectl -n k10-granular-test patch cm app-config --type merge \
  -p '{"data":{"marker":"v2 -- intended change after the backup"}}'

envsubst < 06-restore-pvc-only.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-granular-test -w   # → Complete

kubectl -n k10-granular-test exec deploy/writer -- sha256sum /data/customers.db   # wie in Schritt 1
kubectl -n k10-granular-test get cm app-config -o jsonpath='{.data.marker}'       # bleibt v2
```

```bash
# 4 · Demo 3: Namespace gelöscht → RestorePoint aus dem Export, dann alles zurück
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
# 07-restorepoint-from-content.yaml – die Brücke nach "delete ns"
apiVersion: apps.kio.kasten.io/v1alpha1
kind: RestorePoint
metadata:
  name: before-delete
  namespace: k10-granular-test
spec:
  restorePointContentRef:
    name: ${RESTORE_POINT_CONTENT}     # cluster-scoped, überlebt den Namespace
```
````

<v-clicks>
<ul class="tips">
  <li><code>spec.restorePointContentName</code> in der RestoreAction steht in der Doku, 9.0.12 lehnt es ab – RestorePoint vorher anlegen</li>
  <li>Restore startet keine Pods neu: Werte aus <code>env</code> greifen erst nach <code>rollout restart</code></li>
  <li>Dashboard-Weg für Demo 3: <i>Applications → Removed → k10-granular-test → Restore</i></li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12):
- Backup + Export mit Volume-Daten nach Profile s3: Complete.
- Demo 1: nur ConfigMap, overwriteExisting → Original-Config, Pods nicht neu gestartet, orders-after-backup.txt bleibt.
- Demo 2: nur PVC → PVC neu angelegt, writer von K10 herunter-/hochskaliert, sha256 identisch, Config v2 und web unberührt.
  Achtung: orders-after-backup.txt aus Demo 1 ist danach weg – das ganze Volume geht auf den Stand des Restore Points.
- Demo 3: Deployments, Service, ConfigMap, Secret, PVC zurück; created-at und sha256 wie in Schritt 1.

Schritt 1: items[0] nach Sortierung = ältester Restore Point; direkt nach dem ersten Lauf gibt es nur einen Zeitpunkt
(lokal + exportiert). Bei mehreren Läufen bewusst wählen.

Verifiziert per Test: unknown field "restorePointContentName" in RestoreActionSpec bei K10 9.0.12.
-->
