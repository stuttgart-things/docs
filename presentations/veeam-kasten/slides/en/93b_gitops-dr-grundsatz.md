---
layout: default
num: '09 · GitOps & DR'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Principle</div>

# Manifests from <span class="accent">Git</span>, data from Kasten<span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:22%">Backup type</th><th style="width:43%">DR procedure</th><th style="width:35%">Kasten restore</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Logical (Blueprint)</td><td>Flux/Argo deploys the app with an empty DB, then Kasten loads the dump</td><td><code>dataOnly: true</code> – Blueprint runs <code>pg_restore</code></td></tr>
    <tr><td class="col-aspect">Volume snapshot</td><td>Namespace from Git, HelmRelease <b>suspended</b> → Kasten creates the PVC with the expected name (<code>data-postgres-0</code>) → resume, chart adopts the PVC</td><td>Filter on the PVC only</td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Still protect everything: manifests cost nothing and help when Git itself is gone</li>
  <li><b>Never</b> restore manifests and data from Kasten at the same time – Flux/Argo and Kasten fight over the same objects</li>
  <li>Pitfall: an empty, fresh DB is “green” for Flux – only your own check notices missing data</li>
  <li>A RestoreAction is an <b>event</b>, not a state: do not keep it in Git – otherwise a re-sync puts old data over current data</li>
</ul>
</v-clicks>

<!--
Principle: Git is the source of the desired state of the manifests; Kasten only supplies what is not in Git: data
(PVC contents, dumps). Kasten still protects the whole namespace – the restore is then filtered.

Logical backup (Blueprint, scenario S3): start the app from Git (empty DB, schema possibly from the app), then a
RestoreAction with dataOnly: true → the Kanister restore phase loads the dump via pg_restore/psql.
Verified in the test cluster (K10 9.0.12, 2026-12-15): dataOnly with a pure Blueprint backup (PVC excluded via filter) works – Kasten restarts the
workload, the Blueprint's restore action loads the dump (dropped table is back).

Volume snapshot: Kasten does not fill an existing PVC – it creates one from the snapshot/export (or deletes and
recreates it with dataOnly, docs: "Data-Only Restore follows delete and restore from backup approach for the PVCs").
Way 1: suspend the HelmRelease (flux suspend helmrelease), let a RestoreAction with an includeResources filter on
persistentvolumeclaims/data-postgres-0 create the PVC, flux resume → the StatefulSet binds the existing PVC via
volumeClaimTemplates (name must match exactly: <template>-<sts>-<ordinal>).
Way 2: app already running, dataOnly: true – Kasten scales workloads, replaces PVCs; suspend Flux/Argo meanwhile
so they do not turn the replicas back.

Pitfall "green but empty": health checks verify pods/readiness, not contents → verification job (Topic 10, restore tests).
RestoreAction in Git: Flux/Argo would recreate it on drift or delete/recreate it with prune → only activate it
deliberately in a DR case (next slides).
-->
