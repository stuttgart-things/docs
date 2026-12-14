---
layout: default
num: '05 · App-consistent hooks'
meta: 'Topic 5 · Kanister & Blueprints'
---

<div class="page-label">05 · App-consistent hooks</div>

# Consistent, not <span class="accent">crash-consistent</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: cr.kanister.io/v1alpha1
kind: Blueprint
metadata: { name: mongo-hooks, namespace: kasten-io }
actions:
  backupPrehook:                     # before the CSI snapshot of this workload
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
  backupPosthook:                    # after the snapshot – runs even if it fails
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

# attach the blueprint to the workload (alternative: BlueprintBinding → topic 6)
kubectl -n mongodb annotate deployment mongodb \
  kanister.kasten.io/blueprint=mongo-hooks
```
````

<v-clicks>
<ul class="tips">
  <li>Only reserved names count: <code>backupPrehook</code>, <code>backupPosthook</code>, <code>backup</code>, <code>restore…</code>, <code>delete</code> – typos are silently ignored</li>
  <li>Hooks get 20 min (<code>timeout.blueprintResourceHooks</code>) – writes are blocked while the lock holds</li>
  <li>Changing a blueprint only affects new restore points – the blueprint is stored in the restore point</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12:
- kanister/mongodb/install_app_cons: blueprint mongo-hooks taken verbatim (command without the flags -o errexit -o pipefail,
  otherwise identical); annotation kanister.kasten.io/blueprint on the Deployment.
  The docs create the blueprint with `kubectl --namespace=kasten-io create -f`; metadata.namespace added here.
  Secret name = release name (label app.kubernetes.io/instance); adjust when using auth.existingSecret.
- kanister/reference/action-names: reserved names backupPrehook/backupPosthook/backup/restorePrehook/
  restorePosthook/restore/delete; other names are silently ignored for resource-bound blueprints.
  Timeouts (Helm): timeout.blueprintResourceHooks 20, timeout.backup 45, timeout.restore 600, timeout.retire 45 (minutes).
  Policy override via annotation, e.g. k10.kasten.io/blueprint-resource-hooks-timeout: 45m (Go duration, unit required).
- kanister/reference/phase-lifecycle: backupPosthook "Always runs, even if step 4c failed" → unlock is safe.
  Restore runs restore/restorePosthook of the "blueprint saved in the restore point".
- Template objects depending on workload: .Deployment, .StatefulSet, .DeploymentConfig (OpenShift), .Namespace.
- Kanister pods run as root by default; namespace with PSS restricted ⇒ K10 sets non-root + RuntimeDefault
  seccomp automatically; Helm flag forceRootInBlueprintActions=false + podOverride.securityContext (kanister/hooks).
- From Kubernetes 1.35: Kanister operations with a private registry need an imagePullSecret in every protected
  namespace (kanister/kanister).
Alternative for Postgres: pg_backup_start/pg_backup_stop hooks (kanister/postgresql/install_app_cons) – much
longer, because a psql session must stay open across both hooks.
-->
