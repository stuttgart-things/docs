---
layout: default
num: '04 · Ad-hoc-Backup'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Ad-hoc-Backup</div>

# Einmal sichern, <span class="accent">deklarativ</span><span class="dot">.</span>

````md magic-move
```yaml
# Einmal anlegen: Policy ohne Zeitplan, aber mit Export
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: shop-adhoc, namespace: kasten-io }
spec:
  frequency: '@onDemand'
  selector:
    matchLabels: { k10.kasten.io/appNamespace: shop }   # Deployment, PVC, Service, Ingress
  actions:
  - action: backup
  - action: export
    exportParameters:
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData: { enabled: true }
```
```yaml
# Bei Bedarf: Backup + Export in einem Rutsch
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RunAction
metadata:
  generateName: run-shop-adhoc-
  namespace: kasten-io               # = Namespace der Policy
spec:
  subject:
    kind: Policy
    name: shop-adhoc
    namespace: kasten-io
```
```bash
kubectl create -f runaction-shop-adhoc.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w \
  -o custom-columns=NAME:.metadata.name,STATE:.status.state
kubectl get exportactions.actions.kio.kasten.io -n shop --sort-by=.metadata.creationTimestamp
```
````

<v-clicks>
<ul class="tips">
  <li>Direkte <code>BackupAction</code> geht auch – dann ist der Export ein zweiter, manueller Schritt (<code>ExportAction</code>)</li>
  <li>Kein UI-Klick auf „Snapshot“: das ist nur die BackupAction, ohne Export</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (api/policies, api/actions):
- frequency '@onDemand': "On demand policies run only when the run once button is clicked or a RunAction is created."
- RunAction: spec.subject { kind: Policy, name, namespace }, RunAction liegt im Namespace der Policy.
  Ein Lauf führt alle Actions der Policy aus: backup, danach export.
- Bei @onDemand ist retention nicht erlaubt; manuelle Läufe fallen ohnehin nicht unter die Retention → aufräumen
  (RetireAction oder Dashboard).
- Alternative direkt: eine BackupAction erzeugt nur den lokalen Restore Point;
  ExportAction mit spec.subject = RestorePoint + profile ist ein zweiter Schritt – fehleranfälliger.
- Actions haben generateName → kubectl create, nicht apply.
- Beispiel-Namespace: Deployment + PVC + Service + Ingress; Ingress-Hostname beachten beim Restore (Thema 7, Restore-Fallen).
-->
