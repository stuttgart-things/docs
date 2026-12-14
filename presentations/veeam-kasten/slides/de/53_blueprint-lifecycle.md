---
layout: default
num: '05 · Wo Blueprints eingreifen'
meta: 'Thema 5 · Kanister & Blueprints'
---

<div class="page-label">05 · Wo Blueprints eingreifen</div>

# Zwei Ebenen, ein <span class="accent">Ablauf</span><span class="dot">.</span>

```mermaid
flowchart LR
  A[preHook · Policy] --> B[Discovery]
  B --> C[backupPrehook]
  C --> D[Snapshot / backup]
  D --> E[backupPosthook · immer]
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
  <li>Policy-Hooks: beliebige Action-Namen, Subjekt = Namespace, <b>kein</b> <code>.Profile</code>/<code>kando</code></li>
  <li><code>onFailure</code> erst nach allen Retries, wird selbst nie wiederholt</li>
  <li>Workload-Blueprints greifen pro Ressource – BlueprintBinding schlägt Annotation</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12:
- kanister/reference/phase-lifecycle (Backup): 1 Lock Namespace · 2 Action hook preHook · 3 Discovery + Manifeste ·
  4 je Ressource: 4a backupPrehook, 4b Late Capture, 4c PVC-Snapshots oder backup-Action, 4d backupPosthook (immer),
  4e Staging-PVC-Validierung · 5 Images + Finalisierung · 6 onSuccess ODER onFailure · 7 Cleanup.
  Restore analog: preHook → restorePrehook (nur für Ressourcen, die im Ziel existieren) → Restore → restore/
  restorePosthook → onSuccess/onFailure.
- api/policies: hooks unter backupParameters (auch exportParameters.hooks und RestoreAction.spec.hooks).
  "Hooks do not use Location Profile"; Blueprint muss im Kasten-Namespace liegen; ActionSet mit dem App-Namespace als Subjekt.
- kanister/hooks: preHook-outputArtifacts werden an onSuccess/onFailure als inputArtifacts weitergegeben;
  erfolgreiche Hooks werden nicht wiederholt; onFailure wird nie wiederholt; bei asynchronem Abbruch evtl. gar nicht.
  Multi-Namespace-Policies rufen die Hooks pro Namespace auf. Beispiel-Hook post-export: Namespace-Label patchen.
- kanister/reference/action-names: Annotation k10.kasten.io/blueprint-resource-hooks-timeout (Go-Duration) überschreibt
  timeout.blueprintResourceHooks für diese Policy; ungültiger Wert ⇒ Policy invalid.
- usage/blueprints: BlueprintBinding hat Vorrang vor der Annotation.
- ns-hooks ist ein Beispielname: Blueprint mit Actions before-backup/on-success/on-failure im kasten-io-Namespace.
Late Capture (4b): backupPrehook kann über lateCapture-Output-Artefakte PVCs anlegen (z. B. Dump-PVC), die dann
mitgesichert werden; sie müssen bis 4e gelöscht sein (kanister/reference/late-capture) – eigenes Muster, nicht auf der Folie.
-->
