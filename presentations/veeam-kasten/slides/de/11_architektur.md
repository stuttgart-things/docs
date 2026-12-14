---
layout: default
num: '01 · Architektur & APIs'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Architektur</div>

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

# Echte CRDs (in etcd, GitOps-fähig)
kubectl get crd | grep -E 'kasten|kanister'

# Aggregated APIs (kein CRD, Daten im K10-Catalog)
kubectl get apiservice | grep kio.kasten.io
kubectl api-resources --api-group=actions.kio.kasten.io
```

<v-clicks>
<ul class="tips">
  <li><code>RestorePoint</code>, <code>*Action</code> sind Aggregated APIs → nicht in etcd, kein GitOps-Ziel</li>
  <li>Zustand liegt in den PVCs von <code>catalog</code>, <code>jobs</code>, <code>logging</code>, <code>metering</code> → Schutz über K10 DR (Thema 9)</li>
  <li><code>aggregatedapis-svc</code> down ⇒ <code>kubectl get restorepoints</code> schlägt fehl, Policies/Profiles bleiben lesbar</li>
</ul>
</v-clicks>

</div>

<!--
Hintergrund:
- K10 ist ein Satz von Microservices im Namespace kasten-io (Default).
- Zwei API-Typen:
  * CRDs (config.kio.kasten.io: Profile, Policy, PolicyPreset, TransformSet, BlueprintBinding,
    StorageSecurityContext, StorageSecurityContextBinding; datamover.kio.kasten.io: FileRecoverySession;
    reporting.kio.kasten.io: Report; dist.kio.kasten.io: Multi-Cluster; auth.kio.kasten.io: K10ClusterRoleBinding;
    cr.kanister.io: Blueprint, ActionSet, Profile)
  * Aggregated APIs, bedient durch aggregatedapis-svc
    (actions.kio.kasten.io: BackupAction, RestoreAction, ExportAction, ImportAction, RunAction, RetireAction, CancelAction, …;
    apps.kio.kasten.io: RestorePoint, RestorePointContent, ClusterRestorePoint, Application;
    repositories.kio.kasten.io: StorageRepository; vault.kio.kasten.io: Passkey;
    dr.kio.kasten.io: KastenDRReview, KastenDRRestore)
- OpenShift: zusätzlich das Console-Plugin "veeam-kasten-console-plugin" (verifiziert im Operator-Bundle 9.0.12).

Images im OpenShift-Bundle 9.0.12 (relatedImages, = Komponenten dieser Version):
aggregatedapis, auth, bloblifecyclemanager, catalog, configmap-reload, controllermanager, crypto, dashboardbff,
datamover, dex, events, executor, frontend, frsession, garbagecollector, gateway, init, jobs, k10-operator,
k10tools, kanister, kanister-tools, logging, metering, metric-sidecar, ocpconsoleplugin, prometheus,
repositories, state, upgrade, vbrintegrationapi.
PVCs (Chart 9.0.12, global.persistence): catalog, jobs, logging, metering (+ prometheus, falls aktiv).
Verifiziert: Kind → API-Gruppe gegen docs.kasten.io/latest/api/* (9.0.12). APIService-Objekte im gerenderten Chart 9.0.12:
v1alpha1.{actions,apps,dr,repositories,vault}.kio.kasten.io → genau diese Gruppen sind aggregiert.
Actions-Kinds laut Doku: Backup/BackupCluster/Restore/RestoreCluster/BatchRestore/Export/Import/Run/Retire/Cancel/
Report/Upgrade/ValidateAction. Die Befehle auf der Folie zeigen die echte Liste im Kundencluster.

Doku:
- https://docs.kasten.io/latest/api/concepts/
- https://docs.kasten.io/latest/api/
-->
