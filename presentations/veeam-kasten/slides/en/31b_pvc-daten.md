---
layout: default
num: '03 · PVC data'
meta: 'Topic 3 · Export & Datamover'
---

<div class="page-label">03 · PVC data</div>

# Kasten finds PVCs <span class="accent">on its own</span><span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 16px;">

<div class="surface" style="padding: 22px 28px;">
<div class="eyebrow" style="font-size: 16px;">Crash-consistent is enough</div>
<ul class="tips">
  <li>Static web content, upload directory with PDFs, nightly reports</li>
  <li>Anything not being written right now</li>
</ul>
</div>

<div class="surface-accent" style="padding: 22px 28px;">
<div class="eyebrow" style="font-size: 16px;">App-consistent required</div>
<ul class="tips">
  <li>Databases, queues, Vault – anything with open transactions</li>
  <li>Kanister Blueprint: hook or dump (<code>pg_dump</code>) – Topic 5, scenario S3</li>
</ul>
</div>

</div>

<v-clicks>
<ul class="tips" style="margin-top: 22px;">
  <li>Nothing changes in the policy – prerequisites: CSI with snapshots, snapshot CRDs + controller, VolumeSnapshotClass with <code>k10.kasten.io/is-snapshot-class: "true"</code></li>
  <li>Export stores only used data (5 of 10 GiB), compressed, deduplicated, incremental from the 2nd run</li>
  <li>Restore always creates a PVC of the original size – no portable archive; if you need a <code>tar</code>, build your own job/Blueprint</li>
</ul>
</v-clicks>

<!--
- Kasten discovers all PVCs in the app namespace automatically; the policy needs no volume list.
- Prerequisites (Topic 1, CSI snapshots): CSI driver with snapshot support, external-snapshotter CRDs
  (snapshot.storage.k8s.io) + snapshot controller, exactly one VolumeSnapshotClass per driver with the Kasten annotation.
  Check: k10tools primer / k10_primer.sh csi -s <sc>.
- CSI snapshots are crash-consistent: state as after a power loss. Sufficient for files not being written.
  Databases usually survive it (WAL/journal), but without guarantee → Blueprint.
- Space: filesystem mode export reads the files of the clone → only used blocks/files, Kopia deduplicates + compresses,
  incremental from the second export. Block mode: with CBT only changed blocks, without CBT the whole volume is read
  (previous slide), repository usage is still deduplicated.
- Restore: always a new PVC with the original size (and StorageClass, optionally changed via transform, Topic 8).
  No download as archive; single files via FileRecoverySession (Topic 7).
-->
