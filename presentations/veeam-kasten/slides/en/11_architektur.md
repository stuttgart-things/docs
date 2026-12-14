---
layout: default
num: '01 · Architecture & APIs'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Architecture</div>

# CRDs vs. <span class="accent">Aggregated APIs</span><span class="dot">.</span>

```mermaid {scale: 0.9}
flowchart LR
  UI[Dashboard] --> GW[gateway]
  GW --> API[kube-apiserver]
  CLI[kubectl / GitOps] --> API
  API -- "Aggregated APIs<br/>actions · apps ·<br/>repositories · vault" --> AGG[aggregatedapis-svc]
  API -- "CRDs<br/>config · reporting ·<br/>dist · auth · cr.kanister" --> CTRL[controllermanager-svc]
  AGG --> CAT[(catalog-svc)]
  CTRL --> EXE[executor-svc]
  EXE --> KAN[kanister-svc]
  EXE --> CRY[crypto-svc]
```

<div style="display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 40px; margin-top: 12px; align-items: start;">

```bash {1|3-4|6-8|all}
kubectl get deploy,pvc -n kasten-io

# Real CRDs (in etcd, GitOps-capable)
kubectl get crd | grep -E 'kasten|kanister'

# Aggregated APIs (no CRD, data in the K10 catalog)
kubectl get apiservice | grep kio.kasten.io
kubectl api-resources --api-group=actions.kio.kasten.io
```

<v-clicks>
<ul class="tips">
  <li><code>RestorePoint</code>, <code>*Action</code> are Aggregated APIs → not in etcd, no GitOps target</li>
  <li>State lives in the PVCs of <code>catalog</code>, <code>jobs</code>, <code>logging</code>, <code>metering</code> → protect via K10 DR (Topic 9)</li>
  <li><code>aggregatedapis-svc</code> down ⇒ <code>kubectl get restorepoints</code> fails, Policies/Profiles stay readable</li>
</ul>
</v-clicks>

</div>

<!--
Background:
- K10 is a set of microservices in the namespace kasten-io (default).
- Two API types:
  * CRDs (config.kio.kasten.io: Profile, Policy, PolicyPreset, TransformSet, BlueprintBinding,
    StorageSecurityContext, StorageSecurityContextBinding; datamover.kio.kasten.io: FileRecoverySession;
    reporting.kio.kasten.io: Report; dist.kio.kasten.io: Multi-Cluster; auth.kio.kasten.io: K10ClusterRoleBinding;
    cr.kanister.io: Blueprint, ActionSet, Profile)
  * Aggregated APIs, served by aggregatedapis-svc
    (actions.kio.kasten.io: BackupAction, RestoreAction, ExportAction, ImportAction, RunAction, RetireAction, CancelAction, …;
    apps.kio.kasten.io: RestorePoint, RestorePointContent, ClusterRestorePoint, Application;
    repositories.kio.kasten.io: StorageRepository; vault.kio.kasten.io: Passkey;
    dr.kio.kasten.io: KastenDRReview, KastenDRRestore)
- OpenShift: additionally the console plugin "veeam-kasten-console-plugin" (verified in operator bundle 9.0.12).

Images in the OpenShift bundle 9.0.12 (relatedImages, = components of this version):
aggregatedapis, auth, bloblifecyclemanager, catalog, configmap-reload, controllermanager, crypto, dashboardbff,
datamover, dex, events, executor, frontend, frsession, garbagecollector, gateway, init, jobs, k10-operator,
k10tools, kanister, kanister-tools, logging, metering, metric-sidecar, ocpconsoleplugin, prometheus,
repositories, state, upgrade, vbrintegrationapi.
PVCs (chart 9.0.12, global.persistence): catalog, jobs, logging, metering (+ prometheus, if enabled).
Verified: kind → API group against docs.kasten.io/latest/api/* (9.0.12). APIService objects in the rendered chart 9.0.12:
v1alpha1.{actions,apps,dr,repositories,vault}.kio.kasten.io → exactly these groups are aggregated.
Action kinds per the docs: Backup/BackupCluster/Restore/RestoreCluster/BatchRestore/Export/Import/Run/Retire/Cancel/
Report/Upgrade/ValidateAction. The commands on the slide show the real list in the customer cluster.

Docs:
- https://docs.kasten.io/latest/api/concepts/
- https://docs.kasten.io/latest/api/
-->
