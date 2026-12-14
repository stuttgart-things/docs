---
layout: default
num: '01 · Pre-Flight'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Pre-Flight</div>

# Primer &amp; <span class="accent">Smoke-Test</span><span class="dot">.</span>

```bash {1-2|4-7|9-11}
# Cluster-Check: K8s-Version, RBAC, CSI-Treiber, VolumeSnapshotClasses
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash

# CSI-Roundtrip für eine konkrete StorageClass:
# PVC → Snapshot → Restore → Daten vergleichen
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh \
  | bash /dev/stdin -s <storageclass>

# Nach der Installation
kubectl get pods -n kasten-io
kubectl get events -n kasten-io --sort-by=.lastTimestamp | tail
```

<v-clicks>
<ul class="tips">
  <li>Primer startet Pods im aktuellen Namespace → Wegwerf-Namespace wählen; braucht Cluster-Admin</li>
  <li>Version in der URL = Zielversion – ältere Primer prüfen gegen eine alte Support-Matrix</li>
  <li><code>-s &lt;sc&gt;</code> ist der wertvolle Test: findet fehlende <code>k10.kasten.io/is-snapshot-class</code>-Annotation (→ Thema 3)</li>
  <li><Ocp /> StorageClass <code>ocs-storagecluster-ceph-rbd</code>, Namespace per <code>oc project</code>; Status zusätzlich über <code>oc get k10 k10 -n kasten-io</code></li>
</ul>
</v-clicks>

<!--
Primer = Pre-Flight-Script von Kasten. Prüft u. a.:
- Kubernetes-Version gegen Support-Matrix
- RBAC / Aggregated-API-Fähigkeit
- CSI-Treiber, VolumeSnapshot-CRDs, VolumeSnapshotClasses und deren K10-Annotation
- mit -s <StorageClass>: vollständiger Snapshot-/Restore-Roundtrip auf dieser StorageClass

Air-Gapped: Primer-Image muss aus der eigenen Registry kommen (-i <image>).
⚠️ prüfen: Syntax `bash /dev/stdin -s <sc>` und `-i` (Kenntnisstand 6.x–8.x). In neueren Versionen gibt es
zusätzlich `k10tools primer` bzw. `k10tools primer storage check csi -f <config>`.
→ https://docs.kasten.io/latest/install/requirements.html#pre-flight-checks
⚠️ prüfen: Download-Pfad docs.kasten.io/downloads/<version>/tools/k10_primer.sh für 9.0.12.

OpenShift: Name der ODF-RBD-StorageClass ist Default bei ODF-Installationen (ocs-storagecluster-ceph-rbd),
beim Kunden mit `oc get sc` prüfen.
-->
