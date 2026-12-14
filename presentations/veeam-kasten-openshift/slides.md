---
theme: default
title: Veeam Kasten auf OpenShift – Technical Deep Dive
info: |
  Technischer Deep Dive zu Veeam Kasten (K10) auf OpenShift.
  Vorbereitung und Nachschlagewerk – Snippets sind lauffähig gedacht.
transition: slide-left
highlighter: shiki
lineNumbers: true
mdc: true
drawings:
  persist: false
colorSchema: light
layout: cover
---

# Veeam Kasten auf OpenShift

Technical Deep Dive – Architektur, Policies, Kanister, Restore & DR

<div class="abs-bl m-6 text-sm opacity-60">
Ziel-Version: Veeam Kasten 9.0.x · OpenShift 4.14+ · ODF / Ceph-RBD
</div>

<!--
Zielgruppe: Kollegen beim Kunden, Kasten ist teilweise schon im Einsatz → keine Grundlagen.
Der Deck ist gleichzeitig Nachschlagewerk: alle Snippets sind zum Kopieren gedacht.

Versionsstand (verifiziert gegen das zertifizierte OpenShift-Operator-Bundle,
github.com/redhat-openshift-ecosystem/certified-operators → operators/k10-kasten-operator-rhmp):
- neuestes Bundle: 9.0.12, Channel "stable"
- unterstützte OCP-Versionen laut Bundle: v4.14 – v5.0 (com.redhat.openshift.versions)

⚠️ prüfen: Stand beim Kunden (Kasten-Version, OCP-Version) vor dem Termin abfragen.
Release Notes: https://docs.kasten.io/latest/releasenotes.html
-->

---
layout: default
---

# Agenda

<v-clicks>

1. **Architektur & Installation** – Services, APIs, Operator, Primer
2. **Location Profiles & Immutability** – S3 Object Lock
3. **CSI-Snapshots** – VolumeSnapshotClass & `k10.kasten.io/is-snapshot-class`
4. **Policies & Policy-as-Code** – Snapshot + Export, Retention, Selector, GitOps
5. **Kanister** – Blueprint, ActionSet, Profile, `kando`; Hooks vs. logisches Backup
6. **BlueprintBinding**
7. **Restore & RestorePoints** – anderer Namespace/Cluster, Teil-Restore
8. **Transforms** – StorageClass, Routes, ImageStreams
9. **Disaster Recovery** & Multi-Cluster
10. **Betrieb** – Monitoring, Reports, Alerting, Troubleshooting

</v-clicks>

<!--
Ablauf: pro Thema 1–3 Folien, jeweils ein Snippet + Stolperfallen.
Details und Links stehen in den Speaker Notes.
-->

---
layout: section
---

# 1 · Architektur & Installation

---

# Architektur & APIs

```mermaid {scale: 0.62}
flowchart LR
  UI[Dashboard /<br/>Console-Plugin] --> GW[gateway]
  GW --> API[kube-apiserver]
  CLI[oc / GitOps] --> API
  API -- "Aggregated APIs<br/>actions · apps ·<br/>repositories · vault" --> AGG[aggregatedapis-svc]
  API -- "CRDs<br/>config · reporting ·<br/>dist · auth · cr.kanister" --> CTRL[controllermanager-svc]
  AGG --> CAT[(catalog-svc)]
  CTRL --> EXE[executor-svc]
  EXE --> KAN[kanister-svc]
  EXE --> CRY[crypto-svc]
```

<div class="grid grid-cols-2 gap-6 mt-2">
<div>

```bash {1|3-4|6-8|all}
oc get deploy,pvc -n kasten-io

# Echte CRDs (liegen in etcd, GitOps-fähig)
oc get crd | grep -E 'kasten|kanister'

# Aggregated APIs (kein CRD, Daten im K10-Catalog)
oc get apiservice | grep kio.kasten.io
oc api-resources --api-group=actions.kio.kasten.io
```

</div>
<div>

<v-clicks class="text-sm">

- `RestorePoint`, `*Action` sind **Aggregated APIs** → nicht in etcd, kein GitOps-Ziel
- Zustand steckt in den PVCs von `catalog`, `jobs`, `logging`, `metering` → Schutz über **K10 DR** (Thema 9)
- `aggregatedapis-svc` down ⇒ `oc get restorepoints` failt, Policies/Profiles bleiben lesbar

</v-clicks>

</div>
</div>

<!--
Hintergrund:
- K10 ist ein Satz von Microservices im Namespace kasten-io (Default).
- Zwei API-Typen:
  * CRDs (config.kio.kasten.io: Profile, Policy, PolicyPreset, TransformSet, BlueprintBinding, StorageSecurityContext …;
    reporting.kio.kasten.io: Report; dist.kio.kasten.io: Multi-Cluster; auth.kio.kasten.io: K10ClusterRoleBinding;
    cr.kanister.io: Blueprint, ActionSet, Profile)
  * Aggregated APIs, bedient durch aggregatedapis-svc
    (actions.kio.kasten.io: BackupAction, RestoreAction, ExportAction, ImportAction, RunAction, RetireAction, CancelAction, …;
    apps.kio.kasten.io: RestorePoint, RestorePointContent, ClusterRestorePoint, Application;
    repositories.kio.kasten.io: StorageRepository; vault.kio.kasten.io: Passkey)

⚠️ prüfen: Service-Namen und Zuordnung Kind → API-Gruppe stammen aus der 8.x-Doku/meinem Kenntnisstand,
docs.kasten.io war beim Erstellen nicht erreichbar. Die Befehle auf der Folie liefern die echte Liste
für die installierte Version – im Zweifel live zeigen.
⚠️ prüfen: Liste der stateful Services (PVCs) in 9.x – per `oc get pvc -n kasten-io` verifizieren.
Seit 7.5 ist Grafana nicht mehr mitgeliefert (⚠️ prüfen) → Monitoring-Thema 10.

Doku:
- https://docs.kasten.io/latest/architecture/
- https://docs.kasten.io/latest/api/
-->

---

# Installation per Operator (OLM)

````md magic-move {lines: true}
```bash
# 1. Welche Kasten-Pakete bietet der Cluster an? (Free / Terms / Marketplace)
oc get packagemanifests -n openshift-marketplace | grep -i kasten

# Channel + Katalogquelle des gewählten Pakets
oc get packagemanifest k10-kasten-operator-rhmp -n openshift-marketplace \
  -o jsonpath='{.status.catalogSource}{"  "}{.status.defaultChannel}{"\n"}'
```

```yaml {1-4|6-12|14-24}
apiVersion: v1
kind: Namespace
metadata:
  name: kasten-io
---
apiVersion: operators.coreos.com/v1
kind: OperatorGroup
metadata:
  name: kasten-io
  namespace: kasten-io
spec:
  targetNamespaces: [kasten-io]   # nur OwnNamespace/SingleNamespace
---
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: k10-kasten-operator-rhmp
  namespace: kasten-io
spec:
  name: k10-kasten-operator-rhmp      # Paketname aus Schritt 1
  channel: stable
  source: redhat-marketplace          # catalogSource aus Schritt 1
  sourceNamespace: openshift-marketplace
  installPlanApproval: Manual         # Upgrades bewusst freigeben
```

```yaml {1-3|6-9|10-16}
apiVersion: apik10.kasten.io/v1alpha1
kind: K10
metadata:
  name: k10
  namespace: kasten-io
spec:
  global:
    persistence:
      storageClass: ocs-storagecluster-ceph-rbd
  route:
    enabled: true
    tls:
      enabled: true          # Edge-Route
  auth:
    openshift:
      enabled: true          # Login via OpenShift OAuth (Dex)
```
````

<v-clicks class="text-sm">

- Operator ist **Helm-basiert**: `spec` des `K10`-CRs = Helm-Values des Charts → Helm-Values aus der Doku 1:1 nutzbar
- `installModes`: nur **OwnNamespace/SingleNamespace** – kein `AllNamespaces`-OperatorGroup
- `installPlanApproval: Manual`: Upgrades bewusst freigeben, Upgrade-Pfad in Release Notes prüfen

</v-clicks>

<!--
Verifiziert gegen das zertifizierte Bundle k10-kasten-operator-rhmp 9.0.12
(github.com/redhat-openshift-ecosystem/certified-operators):
- Package: k10-kasten-operator-rhmp, Channel: stable (default)
- operatorframework.io/suggested-namespace: kasten-io
- installModes: OwnNamespace + SingleNamespace = true, MultiNamespace + AllNamespaces = false
- Operand: apiVersion apik10.kasten.io/v1alpha1, kind K10, name "k10" (alm-examples)
- spec-Felder aus alm-examples/specDescriptors: route.enabled, route.host, route.tls.enabled,
  global.persistence.storageClass, global.persistence.catalog.size, auth.basicAuth.*, auth.tokenAuth.enabled, metering.mode
- project_layout helm.sdk.operatorframework.io/v1 → Helm-Operator, reconcile-period 2m
- Operator bringt ein OpenShift Console-Plugin mit: "veeam-kasten-console-plugin"
- ClusterPermissions u. a. auf security.openshift.io/securitycontextconstraints → der Operator legt SCCs selbst an,
  kein manuelles `oc adm policy add-scc-to-user` nötig.

Es gibt mehrere Pakete im OperatorHub (Free / Terms-based / Red Hat Marketplace). Daher Schritt 1:
Paketname + catalogSource NICHT raten, sondern per packagemanifest auslesen.
⚠️ prüfen: Paketnamen der Free/Terms-Varianten (vermutlich k10-kasten-operator bzw. k10-kasten-operator-term,
catalogSource certified-operators) – im Kunden-Cluster mit Schritt 1 verifizieren.

⚠️ prüfen: auth.openshift.* – Feldnamen nach Helm-Chart-Doku (Kenntnisstand): auth.openshift.enabled,
auth.openshift.serviceAccount, auth.openshift.clientSecret / clientSecretName, auth.openshift.dashboardURL,
auth.openshift.openshiftURL, auth.openshift.insecureCA, auth.openshift.caCertsAutoExtraction.
Ob in 9.x serviceAccount/dashboardURL automatisch ermittelt werden oder gesetzt werden müssen,
gegen https://docs.kasten.io/latest/access/authentication.html#openshift-authentication prüfen.
(Der OAuth-Client ist ein ServiceAccount mit serviceaccounts.openshift.io/oauth-redirectreference-Annotation;
Dex läuft als Teil von K10.)

Upgrade-Pfad: Kasten unterstützt Upgrades nur über max. eine bestimmte Anzahl Versionen –
⚠️ prüfen https://docs.kasten.io/latest/operating/upgrade.html

Doku:
- https://docs.kasten.io/latest/install/openshift/operator.html
- https://docs.kasten.io/latest/install/advanced.html (Helm-Values)
-->

---

# Pre-Flight: Primer & Smoke-Test

```bash {1-2|4-7|9-12}
# Cluster-Check: K8s/OCP-Version, RBAC, CSI-Treiber, VolumeSnapshotClasses
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash

# CSI-Roundtrip für eine konkrete StorageClass:
# PVC → Snapshot → Restore → Daten vergleichen
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin -s ocs-storagecluster-ceph-rbd

# Nach der Installation
oc get k10 k10 -n kasten-io -o jsonpath='{.status.conditions}' | jq
oc get pods -n kasten-io
oc get route -n kasten-io
```

<v-clicks class="text-sm">

- Primer startet einen Pod im aktuellen Namespace → mit `oc project` einen Wegwerf-NS wählen; braucht Cluster-Admin
- Version in der URL **= Zielversion** – Primer alter Releases prüft gegen alte Support-Matrix
- `-s <sc>` ist der eigentlich wertvolle Test: findet fehlende `k10.kasten.io/is-snapshot-class`-Annotation & kaputte Snapshot-Controller (→ Thema 3)

</v-clicks>

<!--
Primer = Pre-Flight-Script von Kasten. Prüft u. a.:
- Kubernetes/OpenShift-Version gegen Support-Matrix
- Helm/RBAC/Aggregated-API-Fähigkeit
- CSI-Treiber, VolumeSnapshot-CRDs, VolumeSnapshotClasses und deren K10-Annotation
- mit -s <StorageClass>: vollständiger Snapshot-/Restore-Roundtrip auf dieser StorageClass

Air-Gapped: Primer-Image muss aus der eigenen Registry kommen (-i <image>).
⚠️ prüfen: Syntax `bash /dev/stdin -s <sc>` und `-i` (Kenntnisstand 6.x–8.x). In neueren Versionen gibt es
zusätzlich `k10tools primer` bzw. `k10tools primer storage check csi -f <config>`.
docs.kasten.io war beim Erstellen nicht erreichbar → gegen
https://docs.kasten.io/latest/install/requirements.html#pre-flight-checks verifizieren.
⚠️ prüfen: Download-Pfad docs.kasten.io/downloads/<version>/tools/k10_primer.sh für 9.0.12.

`oc get k10 ... .status.conditions`: Helm-Operator setzt Conditions (Initialized, Deployed, ReleaseFailed …)
– bei ReleaseFailed steht die Helm-Fehlermeldung direkt im Status.
-->
