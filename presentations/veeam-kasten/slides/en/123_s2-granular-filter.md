---
layout: default
num: 'S2 · Granular Restore'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S2 · Granular Restore</div>

# Bring back only what is <span class="accent">broken</span><span class="dot">.</span>

<table class="mapping" style="margin-bottom: 18px;">
  <thead><tr><th style="width: 22%">Demo</th><th style="width: 38%">Incident</th><th style="width: 40%">Result</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">1 · ConfigMap only</td><td>Config overwritten, then a new file written to the volume</td><td>Config original again · new file stays · no pod restart</td></tr>
    <tr><td class="col-aspect">2 · PVC only</td><td><code>customers.db</code> deleted, intended config change afterwards</td><td>Data with the same <code>sha256</code> · config change stays</td></tr>
    <tr><td class="col-aspect">3 · Namespace</td><td><code>kubectl delete ns</code> – restore points gone too</td><td>everything back from the export, data identical</td></tr>
  </tbody>
</table>

```yaml
spec:
  overwriteExisting: true        # without it: existing objects are NOT replaced
  filters:
    includeResources:            # same matchers as in the policy
    - { version: v1, resource: configmaps, name: app-config }      # Demo 1
  # - { version: v1, resource: persistentvolumeclaims, name: data } # Demo 2
```

<v-clicks>
<ul class="tips">
  <li>Granular means <b>per resource</b>, not per file: a PVC comes back as a whole</li>
  <li>PVC in the filter: K10 scales the workloads that mount it down and up again</li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12), all three demos Complete.
Manifests: showcase repo kasten/granular-restore (05-restore-configmap-only, 06-restore-pvc-only,
07-restorepoint-from-content, 08-restore-namespace).

Filter rules (from the test):
- Matchers: group / version / resource / name or matchLabels; empty fields match anything. excludeResources = the opposite.
- Without overwriteExisting: true an existing object is not replaced – the restore is "Complete" but changes nothing.
- A PVC filter does not restore Deployments, a Deployment filter does not restore PVCs (see also topic 07 restore variants).
- For single files: restore side by side and copy, or a FileRecoverySession (topic 07).

Test app: ConfigMap app-config (marker as env in Deployment web), Secret, PVC data + Deployment writer,
which writes a 10 MiB customers.db + sha256 once.

Lab note on storage: in the lab this ran on an NFS CSI export without a .snapshot directory. A NAS share that puts a
read-only .snapshot directory into every volume makes the restore of volume data fail
(chtimes .snapshot: read-only file system). Block CSI (e.g. Ceph RBD from ODF) has no such directory.
<Ocp label="ODF" /> ⚠️ verify: CephFS has a hidden .snap directory – test in the cluster whether K10 picks it up in a filesystem export.
-->
