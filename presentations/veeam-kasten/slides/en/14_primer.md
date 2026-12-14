---
layout: default
num: '01 · Pre-Flight'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Pre-Flight</div>

# Primer &amp; <span class="accent">Smoke Test</span><span class="dot">.</span>

```bash {1-4|6-8|10-12}
# Local prerequisites: kubectl, helm >= 3.18, jq + Helm repo "kasten"
# Image version = newest chart in the repo (helm search repo kasten/k10)
helm repo add kasten https://charts.kasten.io/ && helm repo update
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash

# CSI roundtrip for a StorageClass: PVC → Snapshot → Restore
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin csi -s <storageclass> -n k10-primer

# After installation
kubectl get pods -n kasten-io
kubectl get events -n kasten-io --sort-by=.lastTimestamp | tail
```

<v-clicks>
<ul class="tips">
  <li>Job runs in namespace <code>default</code> by default → redirect with <code>-n</code>; temporarily creates SA + ClusterRoleBinding</li>
  <li>Image tag comes from the Helm repo, not the URL – air-gapped: <code>-i &lt;registry&gt;/k10tools:9.0.12</code></li>
  <li><code>csi -s &lt;sc&gt;</code> is the valuable test: catches a missing <code>k10.kasten.io/is-snapshot-class</code> annotation (→ next slides)</li>
  <li><Ocp /> StorageClass <code>ocs-storagecluster-ceph-rbd</code>; also check status via <code>oc get k10 k10 -n kasten-io</code></li>
</ul>
</v-clicks>

<!--
Verified against k10_primer.sh (docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh) and
https://docs.kasten.io/latest/install/requirements/#pre-flight-checks :
- Without argument: basic primer (`./k10tools primer`) – K8s version/settings, StorageClasses, basic CSI check.
- Checker as first argument: `csi` or `blockmount`, then `-s <storageclass>` [-u runAsUser, default 1000]
  or `-f <config.yaml>`; `csi config-yaml` generates a template. → internally `k10tools primer storage check csi`.
- General flags: -i <k10tools image>, -k <kanister-tools image>, -d <imagePullSecret>, -n <namespace> (default "default").
- Script checks locally: kubectl, helm (>= 3.18.0), jq, base64; `helm repo list` must contain charts.kasten.io.
  Without -i it uses gcr.io/kasten-images/k10tools:<newest chart version from `helm search repo kasten/k10`>
  → update the repo first, or set -i for a specific version.
- Creates ServiceAccount + ClusterRoleBinding and cleans them up via trap (cluster admin required).
- Air-gapped per docs: `| bash /dev/stdin -i repo.example.com/k10tools:9.0.12`.
- For upgrades: `k10tools primer upgrade` shows the recommended upgrade path (operating/k10tools).

OpenShift: the ODF RBD StorageClass name is the default on ODF installations (ocs-storagecluster-ceph-rbd);
check at the customer with `oc get sc`. The Operator docs use the same primer call.
-->
