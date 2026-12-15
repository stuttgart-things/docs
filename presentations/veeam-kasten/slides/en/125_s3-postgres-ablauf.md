---
layout: default
num: 'S3 · PostgreSQL'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S3 · PostgreSQL</div>

# The database backs <span class="accent">itself</span> up<span class="dot">.</span>

```mermaid
flowchart LR
  STS["StatefulSet pg-demo<br/>Annotation: blueprint"] -->|Policy| K[K10]
  K -->|backup| BP["Blueprint postgres-logical-bp"]
  BP --> P1["pg_dumpall"] -->|FIFO| P2["kando location push"]
  P2 --> S3[("Location Profile s3<br/>backup.sql")]
  S3 -.->|restore: kando pull → psql| STS
```

```yaml
metadata:                                        # on the workload: one annotation
  annotations: { kanister.kasten.io/blueprint: postgres-logical-bp }
---
actions:                                         # in the policy: where kando writes
- action: backup
  backupParameters: { profile: { name: s3, namespace: kasten-io } }
```

<v-clicks>
<ul class="tips">
  <li>The Blueprint <b>replaces</b> the PVC snapshot: no VolumeSnapshot, after <code>delete ns</code> the PVC comes back empty</li>
  <li>Without <code>backupParameters.profile</code> the Blueprint phase fails – <code v-pre>{{ .Profile }}</code> is empty</li>
  <li>Dump with <code>--clean --if-exists</code>: the restore also works while the table still exists</li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12, PostgreSQL 17.12, official image postgres:17-bookworm):
- Backup Complete (~25 s), Kanister artifact pgBackup type KandoKopiaSnapshot, 5.8 kB dump in Profile s3; NO VolumeSnapshot.
- Export Complete, export type appConfigOnly (the dump is already in S3).
- Demo 1 DROP TABLE → in-place restore: table back with all rows.
- Demo 2 delete ns → restore from the export: StatefulSet/Service/Secret back, new empty PVC (initdb ran), data via psql.
The Blueprint itself is on topic 05 (logical backups); this is about using it.

Why logical: a CSI snapshot of a running DB is crash-consistent. A dump is consistent (one transaction),
storage-independent (other StorageClass, other cluster, newer PG major) and small.
Price: restore time grows with the DB size; point-in-time needs WAL archiving (CNPG/barman), not a dump.
Alternative for big DBs: Blueprint hooks (CHECKPOINT) around the CSI snapshot (topic 05).

Velero comparison: pre-hook pg_dump into an emptyDir + Restic, post-hook pg_restore – expired dumps stack up;
here the Blueprint's delete action cleans up when the restore point is retired.

Lab note: the lab nodes have a containerd AppArmor profile that blocks signals between PG processes →
appArmorProfile: Unconfined in the StatefulSet. Drop it on other nodes.
<Ocp /> ⚠️ verify: the official postgres image wants to run as UID 999 – under the restricted-v2 SCC with a random UID
it does not start without changes. At the customer: Red Hat image (registry.redhat.io/rhel9/postgresql-*) or an operator;
then adapt the Blueprint to the Secret key and Service name.
Manifests: showcase repo kasten/postgres-blueprint.
-->
