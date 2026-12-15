---
layout: default
num: '09 · DR mit Flux'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Flux</div>

# Erst <span class="accent">healthy</span>, dann Restore<span class="dot">.</span>

````md magic-move
```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: shop-app, namespace: flux-system }
spec:
  interval: 10m
  path: ./apps/shop                  # App mit leerer DB
  sourceRef: { kind: GitRepository, name: flux-system }
  prune: true
  wait: true                         # Health aller Objekte abwarten
  timeout: 10m
---
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: shop-dr-restore, namespace: flux-system }   # nur im DR-Overlay
spec:
  dependsOn: [{ name: shop-app }]
  interval: 1h
  path: ./dr/shop                    # ServiceAccount + RBAC + Restore-Job
  sourceRef: { kind: GitRepository, name: flux-system }
  wait: true                         # Job muss erfolgreich enden
  timeout: 30m
```
```bash
# dr/shop/restore-latest.sh – läuft als Job im Namespace shop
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
  <li><code>dependsOn</code> koppelt zeitlich: Restore startet erst, wenn <code>shop-app</code> Ready ist</li>
  <li>RestorePoint-Namen ändern sich mit jedem Lauf → der Job sucht den neuesten, nie einen festen Namen in Git</li>
</ul>
</v-clicks>

<!--
Aufbau im Git (Beispiel):
  clusters/prod/      → nur shop-app
  clusters/dr/        → shop-app + shop-dr-restore (DR-Overlay; im Normalbetrieb nicht aktiv)
So ist die RestoreAction kein Dauerzustand: sie entsteht einmal, wenn der DR-Cluster gebootstrapped wird.

- Flux Kustomization v1: dependsOn, wait (Health aller angewendeten Objekte, inkl. Jobs → Complete), timeout.
- Job: eigenes Image mit sh + kubectl, restartPolicy: Never, backoffLimit: 0. ServiceAccount braucht
  get/list restorepoints (apps.kio.kasten.io) und create/get restoreactions (actions.kio.kasten.io) im Namespace
  – z. B. RoleBinding auf die Kasten-ClusterRole k10-basic. ⚠️ prüfen: Rechte von k10-basic im Testcluster
  (kubectl auth can-i --as=system:serviceaccount:shop:kasten-restore create restoreactions.actions.kio.kasten.io -n shop).
- Im DR-Cluster stammen die RestorePoints aus dem Import (Import-Policy, Folie davor) – Label k10.kasten.io/exportProfile
  filtert auf exportierte Stände. ⚠️ prüfen: Labels importierter RestorePoints.
- kubectl wait mit jsonpath auf Aggregated APIs: State-Werte Pending, Running, Complete, Failed.
  Fehlerfall (Failed) zusätzlich abfangen, sonst wartet der Job bis zum Timeout.
- Danach Datenprüfung (Zeilen zählen, neuester Eintrag) als eigener Job → Thema 10.
-->
