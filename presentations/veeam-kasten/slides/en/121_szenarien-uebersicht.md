---
layout: default
num: '11 · Overview'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">11 · Overview</div>

# One pattern, <span class="accent">four</span> scenarios<span class="dot">.</span>

<p class="lede" style="font-size: 26px; margin-bottom: 22px;">
Prepare → <b>Back up</b> (RunAction) → Break it → <b>Bring it back</b> (RestoreAction) → Verify
</p>

<table class="mapping">
  <thead><tr><th style="width: 7%">#</th><th style="width: 25%">Scenario</th><th style="width: 34%">Incident</th><th style="width: 34%">Technique</th></tr></thead>
  <tbody>
    <tr><td class="col-topic">S1</td><td class="col-aspect">Resources only</td><td>Namespace gone, YAML only</td><td>Policy + export · restore side by side</td></tr>
    <tr><td class="col-topic">S2</td><td class="col-aspect">Granular restore</td><td>ConfigMap broken · data gone · <code>delete ns</code></td><td><code>includeResources</code> · RestorePoint from content</td></tr>
    <tr><td class="col-topic">S3</td><td class="col-aspect">PostgreSQL</td><td><code>DROP TABLE</code> · <code>delete ns</code></td><td>Blueprint: <code>pg_dumpall</code> → S3</td></tr>
    <tr><td class="col-topic">S4</td><td class="col-aspect">Vault (Raft)</td><td>Secret + policy deleted · <code>delete ns</code></td><td>Blueprint: Raft snapshot, restore into an empty Vault</td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Every incident is made provable <b>before</b> the restore: marker, <code>sha256sum</code>, test data</li>
  <li>Every action is watched until <code>Complete</code> – <code>kubectl get … -w</code>, not "looks fine"</li>
</ul>
</v-clicks>

<!--
Order = increasing complexity:
S1 without data (appConfigOnly), S2 with PVC data and filters, S3/S4 application-consistent via a Kanister Blueprint.

Common building blocks in all four:
- RunAction (actions.kio.kasten.io) with generateName → always `kubectl create -f`, never `apply`.
- The RestoreAction lives in the TARGET namespace.
- After `kubectl delete ns` the RestorePoints are gone, the cluster-scoped RestorePointContent of the export is not →
  re-create a RestorePoint from it (S2, S3, S4).

Manifests: github.com/stuttgart-things/platform-engineering-showcase/tree/main/kasten
(kubernetes-resources-only, granular-restore, postgres-blueprint, vault-raft-blueprint).
-->
