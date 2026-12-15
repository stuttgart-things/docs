---
layout: default
num: '01 · Snapshot ≠ Backup'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Snapshot ≠ Backup</div>

# A snapshot is <span class="accent">not</span> a backup<span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:20%">Stage</th><th style="width:28%">Where does it live?</th><th style="width:26%">Gone when …</th><th style="width:26%">UI / Action</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Snapshot (PVC)</td><td>CSI snapshot on the <b>same</b> storage as the data</td><td>Storage outage, array lost</td><td>“Snapshot” · <code>BackupAction</code></td></tr>
    <tr><td class="col-aspect">Snapshot (no PVC)</td><td>Only manifests in the Kasten catalog – <b>inside the cluster</b></td><td>Cluster or Kasten lost</td><td>“Snapshot” · <code>BackupAction</code></td></tr>
    <tr><td class="col-aspect">Export</td><td>Kopia repository in the Location Profile (S3, NFS, VBR)</td><td>Bucket deleted – hence immutable (Topic 2)</td><td>“Export” · <code>ExportAction</code></td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Every policy gets an <code>export</code> action to a Location Profile – only then is it a backup</li>
  <li>The export is not JSON in a bucket: encrypted, deduplicated, incremental – only Kasten can read and restore it</li>
  <li>First question in an existing setup: <code>kubectl get exportactions.actions.kio.kasten.io -A</code> – empty means: there is no backup</li>
</ul>
</v-clicks>

<!--
Core message of the whole workshop. Typical pattern in grown installations: “Snapshot” is clicked in the dashboard
or a policy without export is created → only BackupActions and local restore points exist.

- CSI snapshots are copy-on-write references in the same storage system (array, Ceph pool, vSAN datastore).
  If the storage fails or the volume is deleted together with its snapshots, everything is gone.
- Without a PVC (only Deployments, ConfigMaps, Services …) the “snapshot” consists only of the manifests in the
  Kasten catalog (PVC catalog-pv-claim in namespace kasten-io). Cluster gone → catalog gone → restore points gone.
  Countermeasure for the catalog itself: Kasten DR (Topic 9).
- Export (docs.kasten.io 9.0.12, usage/protect): metadata + volume data to the Location Profile; format is a
  Kopia repository (content-addressed, deduplicated, compressed, encrypted with the Kasten passkey).
  The bucket only shows pack files – no plain YAML, no tar. Restore only via Kasten (also on another cluster via import).
- Check: kubectl get exportactions -A (actions.kio.kasten.io) – no entries = never exported.
  Dashboard: policies without export icon.
-->
