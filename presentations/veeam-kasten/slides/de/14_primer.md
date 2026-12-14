---
layout: default
num: '01 · Pre-Flight'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Pre-Flight</div>

# Primer &amp; <span class="accent">Smoke-Test</span><span class="dot">.</span>

```bash {1-4|6-8|10-12}
# Voraussetzungen lokal: kubectl, helm >= 3.18, jq + Helm-Repo "kasten"
# Image-Version = neuestes Chart im Repo (helm search repo kasten/k10)
helm repo add kasten https://charts.kasten.io/ && helm repo update
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash

# CSI-Roundtrip für eine StorageClass: PVC → Snapshot → Restore
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin csi -s <storageclass> -n k10-primer

# Nach der Installation
kubectl get pods -n kasten-io
kubectl get events -n kasten-io --sort-by=.lastTimestamp | tail
```

<v-clicks>
<ul class="tips">
  <li>Job läuft per Default im Namespace <code>default</code> → mit <code>-n</code> umlenken; legt temporär SA + ClusterRoleBinding an</li>
  <li>Image-Tag kommt aus dem Helm-Repo, nicht aus der URL – Air-Gapped: <code>-i &lt;registry&gt;/k10tools:9.0.12</code></li>
  <li><code>csi -s &lt;sc&gt;</code> ist der wertvolle Test: findet fehlende <code>k10.kasten.io/is-snapshot-class</code>-Annotation (→ nächste Folien)</li>
  <li><Ocp /> StorageClass <code>ocs-storagecluster-ceph-rbd</code>; Status zusätzlich über <code>oc get k10 k10 -n kasten-io</code></li>
</ul>
</v-clicks>

<!--
Verifiziert gegen k10_primer.sh (docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh) und
https://docs.kasten.io/latest/install/requirements/#pre-flight-checks :
- Ohne Argument: Basis-Primer (`./k10tools primer`) – K8s-Version/Settings, StorageClasses, CSI-Basischeck.
- Checker als erstes Argument: `csi` oder `blockmount`, dann `-s <storageclass>` [-u runAsUser, Default 1000]
  oder `-f <config.yaml>`; `csi config-yaml` erzeugt eine Vorlage. → intern `k10tools primer storage check csi`.
- Allgemeine Flags: -i <k10tools-Image>, -k <kanister-tools-Image>, -d <imagePullSecret>, -n <Namespace> (Default "default").
- Script prüft lokal: kubectl, helm (>= 3.18.0), jq, base64; `helm repo list` muss charts.kasten.io enthalten.
  Ohne -i nimmt es gcr.io/kasten-images/k10tools:<neueste Chart-Version aus `helm search repo kasten/k10`>
  → Repo vorher updaten bzw. für eine bestimmte Version -i setzen.
- Legt ServiceAccount + ClusterRoleBinding an und räumt per trap wieder ab (Cluster-Admin nötig).
- Air-Gapped laut Doku: `| bash /dev/stdin -i repo.example.com/k10tools:9.0.12`.
- Für Upgrades: `k10tools primer upgrade` zeigt den empfohlenen Upgrade-Pfad (operating/k10tools).

OpenShift: Name der ODF-RBD-StorageClass ist Default bei ODF-Installationen (ocs-storagecluster-ceph-rbd),
beim Kunden mit `oc get sc` prüfen. Die Operator-Doku nutzt denselben Primer-Aufruf.
-->
