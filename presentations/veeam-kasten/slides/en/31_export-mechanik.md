---
layout: default
num: '03 · Export Mechanics'
meta: 'Topic 3 · Export & Datamover'
---

<div class="page-label">03 · Export Mechanics</div>

# From Snapshot to <span class="accent">Backup</span><span class="dot">.</span>

```mermaid
flowchart LR
  P[PVC] -->|Backup| S[CSI VolumeSnapshot]
  S -->|clone| C[temporary PVC<br/>export StorageClass]
  C -->|mount| D[Datamover pod]
  S -. block mode via provider API .-> D
  D -->|dedupe · compress · encrypt| R[(Repository<br/>Location Profile)]
```

<v-clicks>
<ul class="tips">
  <li><code>volumeMode: Filesystem</code> → mount clone, dedupe client-side · <code>Block</code> → block level, with CBT only changed blocks</li>
  <li>Every export provisions temporary PVCs: source StorageClass with <code>reclaimPolicy: Retain</code> ⇒ clones stay in the storage</li>
  <li>The repository belongs exclusively to K10 – never clean up, copy or “repair” the bucket yourself</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (usage/protect, api/actions, install/storage):
- Export = app metadata + Snapshot data; target object storage, NFS/SMB file storage or Veeam Repository.
- Mechanism per volume by volumeMode: Filesystem Mode Export (clone of the PV from the Snapshot, mounted in a temporary pod;
  deduplicates, compresses, encrypts, uploads) or Block Mode Export (block level; with CBT
  incremental without client-side fingerprinting, without CBT the whole volume is read; uses provider APIs
  for reading, otherwise a clone in block mode). Filesystem volumes can be exported via block mode (annotation, Topic 1).
- Block mode exports to object storage/NFS: periodic compaction synthesizes new full backups from the
  incremental chain (references only, no upload).
- api/actions "Configuring Alternate Export StorageClass": temporary PVCs use the source StorageClass by default;
  with reclaimPolicy: Retain the clones cannot be cleaned up automatically in the storage.
- Warning usage/protect: repositories are managed exclusively by K10; any manual access is unsupported and
  can destroy Restore Points.
- VBR as target: one Datamover pod per export uploads all volumes; block mode mandatory.

Not on the slide, but a good question for the audience: where do the temporary pods/PVCs run, how many in parallel?
→ Verified in the test cluster (K10 9.0.12, 2026-12-15): temporary pods (copy-vol-data-*, data-mover-svc-*, create-repo-*, repo-access-*) and the clone PVC
  (kanister-pvc-*, source StorageClass) run in kasten-io, not in the app namespace. Live: `kubectl get pvc,pod -n kasten-io -w`.
-->
