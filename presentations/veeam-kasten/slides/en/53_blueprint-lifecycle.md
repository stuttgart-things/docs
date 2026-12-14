---
layout: default
num: '05 · Where blueprints step in'
meta: 'Topic 5 · Kanister & Blueprints'
---

<div class="page-label">05 · Where blueprints step in</div>

# Two levels, one <span class="accent">flow</span><span class="dot">.</span>

```mermaid
flowchart LR
  A[preHook · Policy] --> B[Discovery]
  B --> C[backupPrehook]
  C --> D[Snapshot / backup]
  D --> E[backupPosthook · always]
  E --> F[onSuccess / onFailure]
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata:
  name: shop-daily
  namespace: kasten-io
  annotations: { k10.kasten.io/blueprint-resource-hooks-timeout: 45m }
spec:
  actions:
  - action: backup
    backupParameters:
      profile: { name: s3-profile, namespace: kasten-io }
      hooks:
        preHook:   { blueprint: ns-hooks, actionName: before-backup }
        onSuccess: { blueprint: ns-hooks, actionName: on-success }
        onFailure: { blueprint: ns-hooks, actionName: on-failure }
```

<v-clicks>
<ul class="tips">
  <li>Policy hooks: any action names, subject = namespace, <b>no</b> <code>.Profile</code>/<code>kando</code></li>
  <li><code>onFailure</code> only after all retries, never retried itself</li>
  <li>Workload blueprints act per resource – BlueprintBinding beats annotation</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12:
- kanister/reference/phase-lifecycle (backup): 1 lock namespace · 2 action hook preHook · 3 discovery + manifests ·
  4 per resource: 4a backupPrehook, 4b late capture, 4c PVC snapshots or backup action, 4d backupPosthook (always),
  4e staging PVC validation · 5 images + finalization · 6 onSuccess OR onFailure · 7 cleanup.
  Restore likewise: preHook → restorePrehook (only for resources that exist in the target) → restore → restore/
  restorePosthook → onSuccess/onFailure.
- api/policies: hooks under backupParameters (also exportParameters.hooks and RestoreAction.spec.hooks).
  "Hooks do not use Location Profile"; blueprint must be in the Kasten namespace; ActionSet with the app namespace as subject.
- kanister/hooks: preHook outputArtifacts are passed to onSuccess/onFailure as inputArtifacts;
  successful hooks are not retried; onFailure is never retried; on asynchronous cancel possibly not at all.
  Multi-namespace policies invoke the hooks per namespace. Example hook post-export: patch a namespace label.
- kanister/reference/action-names: annotation k10.kasten.io/blueprint-resource-hooks-timeout (Go duration) overrides
  timeout.blueprintResourceHooks for this policy; invalid value ⇒ policy invalid.
- usage/blueprints: BlueprintBinding takes precedence over the annotation.
- ns-hooks is an example name: blueprint with actions before-backup/on-success/on-failure in the kasten-io namespace.
Late capture (4b): backupPrehook can create PVCs via lateCapture output artifacts (e.g. a dump PVC), which are then
backed up too; they must be deleted by 4e (kanister/reference/late-capture) – a pattern of its own, not on the slide.
-->
