---
layout: default
num: '04 · Ad-hoc backup'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Ad-hoc backup</div>

# Back up once, <span class="accent">declaratively</span><span class="dot">.</span>

````md magic-move
```yaml
# Create once: policy without schedule, but with export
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
# When needed: backup + export in one go
apiVersion: actions.kio.kasten.io/v1alpha1
kind: RunAction
metadata:
  generateName: run-shop-adhoc-
  namespace: kasten-io               # = namespace of the policy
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
  <li>A direct <code>BackupAction</code> works too – then the export is a second, manual step (<code>ExportAction</code>)</li>
  <li>No UI click on “Snapshot”: that is just the BackupAction, without export</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (api/policies, api/actions):
- frequency '@onDemand': "On demand policies run only when the run once button is clicked or a RunAction is created."
- RunAction: spec.subject { kind: Policy, name, namespace }, the RunAction lives in the policy's namespace.
  One run executes all actions of the policy: backup, then export.
- With @onDemand retention is not allowed; manual runs are not covered by retention anyway → clean up
  (RetireAction or dashboard).
- Direct alternative: a BackupAction only creates the local restore point;
  an ExportAction with spec.subject = RestorePoint + profile is a second step – more error-prone.
- Actions use generateName → kubectl create, not apply.
- Example namespace: Deployment + PVC + Service + Ingress; mind the Ingress hostname on restore (Topic 7, restore pitfalls).
-->
