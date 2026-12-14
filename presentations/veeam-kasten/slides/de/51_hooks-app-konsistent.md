---
layout: default
num: '05 · App-konsistente Hooks'
meta: 'Thema 5 · Kanister & Blueprints'
---

<div class="page-label">05 · App-konsistente Hooks</div>

# Konsistent statt <span class="accent">crash-konsistent</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: cr.kanister.io/v1alpha1
kind: Blueprint
metadata: { name: mongo-hooks, namespace: kasten-io }
actions:
  backupPrehook:                     # vor dem CSI-Snapshot dieses Workloads
    phases:
    - func: KubeExec
      name: lockMongo
      objects:
        mongoDbSecret:
          kind: Secret
          name: '{{ index .Object.metadata.labels "app.kubernetes.io/instance" }}'
          namespace: '{{ .Deployment.Namespace }}'
      args:
        namespace: '{{ .Deployment.Namespace }}'
        pod: '{{ index .Deployment.Pods 0 }}'
        container: mongodb
        command:
        - bash
        - -c
        - |
          export MONGODB_ROOT_PASSWORD='{{ index .Phases.lockMongo.Secrets.mongoDbSecret.Data "mongodb-root-password" | toString }}'
          mongosh --authenticationDatabase admin -u root -p "${MONGODB_ROOT_PASSWORD}" --eval="db.fsyncLock()"
```

```yaml
  backupPosthook:                    # nach dem Snapshot – läuft auch, wenn er fehlschlägt
    phases:
    - func: KubeExec
      name: unlockMongo
      objects:
        mongoDbSecret:
          kind: Secret
          name: '{{ index .Object.metadata.labels "app.kubernetes.io/instance" }}'
          namespace: '{{ .Deployment.Namespace }}'
      args:
        namespace: '{{ .Deployment.Namespace }}'
        pod: '{{ index .Deployment.Pods 0 }}'
        container: mongodb
        command:
        - bash
        - -c
        - |
          export MONGODB_ROOT_PASSWORD='{{ index .Phases.unlockMongo.Secrets.mongoDbSecret.Data "mongodb-root-password" | toString }}'
          mongosh --authenticationDatabase admin -u root -p "${MONGODB_ROOT_PASSWORD}" --eval="db.fsyncUnlock()"
```

```bash
kubectl -n kasten-io apply -f mongo-hooks.yaml

# Blueprint an den Workload hängen (Alternative: BlueprintBinding → Thema 6)
kubectl -n mongodb annotate deployment mongodb \
  kanister.kasten.io/blueprint=mongo-hooks
```
````

<v-clicks>
<ul class="tips">
  <li>Nur reservierte Namen zählen: <code>backupPrehook</code>, <code>backupPosthook</code>, <code>backup</code>, <code>restore…</code>, <code>delete</code> – Tippfehler werden still ignoriert</li>
  <li>Hooks haben 20 min (<code>timeout.blueprintResourceHooks</code>) – solange der Lock hält, stehen Writes</li>
  <li>Blueprint ändern wirkt nur auf neue Restore Points – der Blueprint wird im Restore Point mitgespeichert</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12:
- kanister/mongodb/install_app_cons: Blueprint mongo-hooks wörtlich übernommen (command ohne die Flags -o errexit -o pipefail,
  sonst identisch); Annotation kanister.kasten.io/blueprint am Deployment.
  Doku legt den Blueprint mit `kubectl --namespace=kasten-io create -f` an; metadata.namespace hier ergänzt.
  Secret-Name = Release-Name (Label app.kubernetes.io/instance); bei auth.existingSecret anpassen.
- kanister/reference/action-names: reservierte Namen backupPrehook/backupPosthook/backup/restorePrehook/
  restorePosthook/restore/delete; andere Namen werden bei Resource-gebundenen Blueprints still ignoriert.
  Timeouts (Helm): timeout.blueprintResourceHooks 20, timeout.backup 45, timeout.restore 600, timeout.retire 45 (Minuten).
  Policy-Override per Annotation, z. B. k10.kasten.io/blueprint-resource-hooks-timeout: 45m (Go-Duration, Pflicht mit Einheit).
- kanister/reference/phase-lifecycle: backupPosthook "Always runs, even if step 4c failed" → Unlock ist sicher.
  Restore führt restore/restorePosthook des "blueprint saved in the restore point" aus.
- Template-Objekte je nach Workload: .Deployment, .StatefulSet, .DeploymentConfig (OpenShift), .Namespace.
- Kanister-Pods laufen per Default als root; Namespace mit PSS restricted ⇒ K10 setzt non-root + RuntimeDefault
  seccomp automatisch; Helm-Flag forceRootInBlueprintActions=false + podOverride.securityContext (kanister/hooks).
- Ab Kubernetes 1.35: Kanister-Operationen mit privater Registry brauchen ein imagePullSecret in jedem geschützten
  Namespace (kanister/kanister).
Alternative für Postgres: pg_backup_start/pg_backup_stop-Hooks (kanister/postgresql/install_app_cons) – deutlich
länger, weil eine psql-Session über beide Hooks offen bleiben muss.
-->
