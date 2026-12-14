---
layout: default
num: 'S1 · Nur Ressourcen'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S1 · Nur Ressourcen</div>

# Sichern, exportieren, <span class="accent">daneben</span> zurückholen<span class="dot">.</span>

````md magic-move
```yaml
# 1 · Policy: täglich sichern, 3 behalten, nach S3 exportieren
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
# 2 · „Run Once“ als Manifest – lebt im Namespace der Policy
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
# 3 · Ausführen und nachsehen, was wo gelandet ist
kubectl apply -k .                                      # Namespace, ConfigMap, Deployment, Policy
kubectl create -f 04-runaction.yaml                     # generateName → create, nicht apply
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w        # → Complete

kubectl get restorepoints -n k10-test --show-labels     # lokal + exportiert (exportProfile=s3)
kubectl get storagerepositories -n kasten-io            # legt K10 beim ersten Export an
```

```yaml
# 4 · Restore nebenan – die Action lebt im ZIEL-Namespace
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
# 5 · Restore Point wählen, zurückholen, Marker prüfen
kubectl create namespace k10-test-restore
export RESTORE_POINT=$(kubectl get restorepoints -n k10-test \
  -l k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 05-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-test-restore -w   # → Complete

kubectl get deploy,cm -n k10-test-restore
kubectl get cm hello -n k10-test-restore -o jsonpath='{.data.message}'    # Original-Marker
```
````

<v-clicks>
<ul class="tips">
  <li>Ohne PVC exportiert K10 nur die App-Konfiguration – Exporttyp <code>appConfigOnly</code></li>
  <li><code>migrationToken</code> und <code>receiveString</code> trägt K10 selbst in die Policy ein – nicht ins Git, sonst Drift mit Flux/Argo</li>
  <li>„Disaster“ statt „daneben“: <code>delete ns k10-test</code>, dann <code>targetNamespace: k10-test</code></li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12): Backup + Export Complete, Restore in neuen Namespace Complete, ConfigMap-Marker identisch.
Manifeste: showcase-Repo kasten/kubernetes-resources-only (01-namespace … 05-restoreaction, kustomization = 01–03).

Ablauf zum Vorführen:
1. Policy zeigen (Folie Schritt 1) – sie unterscheidet sich nicht von Thema 04.
2. RunAction = "Run Once" im Dashboard (Policies → k10-test-backup → Run Once), nur deklarativ.
3. Zwei Restore Points: einer lokal, einer mit Label k10.kasten.io/exportProfile=s3. Für den Restore den exportierten nehmen –
   der überlebt auch den Verlust des Namespaces/Clusters.
4. RestoreAction im Ziel-Namespace – deshalb den Namespace vorher anlegen.
5. Marker in der ConfigMap belegt, dass die Objekte aus dem Backup stammen und nicht neu erzeugt wurden.

Optional zeigen: Objekte im Bucket (mc ls --recursive <alias>/<bucket>/k10/ | head).
Aufräumen: kubectl delete ns k10-test-restore; kubectl delete -k .
Restore Points / exportierte Daten laufen über die Retention ab (oder im Dashboard löschen).
-->
