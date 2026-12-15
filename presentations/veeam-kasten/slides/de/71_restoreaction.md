---
layout: default
num: '07 · RestoreAction'
meta: 'Thema 7 · Restore'
---

<div class="page-label">07 · RestoreAction</div>

# Restore als <span class="accent">API-Aufruf</span><span class="dot">.</span>

````md magic-move
```bash
# Restore Points der App – neueste zuletzt
kubectl get restorepoints.apps.kio.kasten.io -n shop --sort-by=.metadata.creationTimestamp

# Nur exportierte (Backup im Profile) – lokale Snapshots sind eigene Restore Points
kubectl get restorepoints.apps.kio.kasten.io -n shop -l k10.kasten.io/exportProfile

# optional – sonst legt Kasten den Ziel-Namespace selbst an (mit den Labels der Quelle)
kubectl create namespace shop-restore
```

```yaml
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RestoreAction
metadata:
  generateName: restore-shop-
  namespace: shop-restore            # = Ziel-Namespace
spec:
  subject:
    kind: RestorePoint
    name: scheduled-qtkpwv58rd
    namespace: shop                  # wo der Restore Point liegt
  targetNamespace: shop-restore
  overwriteExisting: false
```

```bash
kubectl create -f restore-shop.yaml

kubectl get restoreactions.actions.kio.kasten.io -n shop-restore -w \
  -o custom-columns=NAME:.metadata.name,STATE:.status.state

# Phasen & Volume-Operationen (Download, Format, StorageClass)
kubectl get --raw /apis/actions.kio.kasten.io/v1alpha1/namespaces/shop-restore/restoreactions/<name>/details \
  | jq '.status.actionDetails.phases'
```
````

<v-clicks>
<ul class="tips">
  <li>Workloads werden <b>immer</b> überschrieben, ServiceAccounts &amp; cluster-weite Ressourcen nur, wenn sie fehlen</li>
  <li>Alles andere bleibt, wie es ist – außer mit <code>overwriteExisting: true</code> (auch immutable Secrets/ConfigMaps)</li>
  <li>RestoreAction löschen lässt den Restore Point unberührt – Aufräumen jederzeit möglich</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/actions RestoreAction, api/restorepoints, usage/restore, usage/restorefiles):
- RestoreAction actions.kio.kasten.io/v1alpha1; metadata.namespace = Ziel-Namespace; spec.subject {kind: RestorePoint,
  name, namespace}; targetNamespace ("will be REMOVED shortly … controlled by the namespace in which the RestoreAction
  resource is created") – Doku-Beispiel setzt es noch, daher hier auch.
- Weitere Felder: overwriteExisting, dataOnly, volumeClones, filters, transforms, pointInTime (nur Kanister-PITR),
  skipWaitForWorkloadReady, artifactOverrideProfile (wenn Restore Points kopiert/verschoben wurden), hooks.
- Status: .status.state (Doku: jsonpath "{.status.state}"), details-Subresource mit .status.actionDetails.phases[]
  inkl. volumeOperations (operation Download, dataFormat, driver, storageClass). Doku nutzt `yq -y`, hier jq (JSON).
- Exportierte Restore Points per Label k10.kasten.io/exportProfile (usage/restorefiles); weitere Labels:
  k10.kasten.io/appName, appNamespace, appType (namespace | virtualMachine).
- overwriteExisting-Semantik aus usage/restore: Workloads always restored; ServiceAccounts & non-namespaced only when
  missing; andere existierende Objekte bleiben ohne Flag; mit Flag auch Immutable Secrets/ConfigMaps (Re-Create).
- Restore Point "scheduled-qtkpwv58rd" ist ein Beispielname (Policy-Runs erzeugen scheduled-*).
- App gelöscht? RestorePointContent (cluster-scoped) bleibt; neuen RestorePoint mit spec.restorePointContentRef im
  Ziel-Namespace anlegen → dann wie oben.
- Vor dem Restore optional ValidateAction (verifyFilesPercent 100 = Full Data Scan, 0 = Metadata Only, failFast).
- Im Testcluster geprüft (K10 9.0.12, 2026-12-15): der Ziel-Namespace muss NICHT existieren – die RestoreAction lässt sich per kubectl auch in einem
  fehlenden Namespace anlegen, Kasten erzeugt ihn (phase-lifecycle Schritt 1) und kopiert die Labels des Quell-Namespace
  (inkl. Policy-Selektor-Labels wie backup: hourly → der Klon fällt unter dieselbe Policy).
-->
