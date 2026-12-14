---
layout: default
num: 'S3 · PostgreSQL'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S3 · PostgreSQL</div>

# Die Datenbank sichert sich <span class="accent">selbst</span><span class="dot">.</span>

```mermaid
flowchart LR
  STS["StatefulSet pg-demo<br/>Annotation: blueprint"] -->|Policy| K[K10]
  K -->|backup| BP["Blueprint postgres-logical-bp"]
  BP --> P1["pg_dumpall"] -->|FIFO| P2["kando location push"]
  P2 --> S3[("Location Profile s3<br/>backup.sql")]
  S3 -.->|restore: kando pull → psql| STS
```

```yaml
metadata:                                        # am Workload: eine Annotation
  annotations: { kanister.kasten.io/blueprint: postgres-logical-bp }
---
actions:                                         # in der Policy: wohin kando schreibt
- action: backup
  backupParameters: { profile: { name: s3, namespace: kasten-io } }
```

<v-clicks>
<ul class="tips">
  <li>Der Blueprint <b>ersetzt</b> den PVC-Snapshot: kein VolumeSnapshot, nach <code>delete ns</code> kommt ein leerer PVC</li>
  <li>Ohne <code>backupParameters.profile</code> scheitert die Blueprint-Phase – <code v-pre>{{ .Profile }}</code> ist leer</li>
  <li>Dump mit <code>--clean --if-exists</code>: Restore klappt auch, wenn die Tabelle noch existiert</li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12, PostgreSQL 17.12, offizielles Image postgres:17-bookworm):
- Backup Complete (~25 s), Kanister-Artefakt pgBackup Typ KandoKopiaSnapshot, 5.8 kB Dump im Profile s3; KEIN VolumeSnapshot.
- Export Complete, Exporttyp appConfigOnly (der Dump liegt schon in S3).
- Demo 1 DROP TABLE → In-place-Restore: Tabelle mit allen Zeilen zurück.
- Demo 2 delete ns → Restore aus dem Export: StatefulSet/Service/Secret zurück, neuer leerer PVC (initdb lief), Daten per psql.
Der Blueprint selbst steht in Thema 05 (Logische Backups); hier geht es um den Einsatz.

Warum logisch: CSI-Snapshot einer laufenden DB ist crash-konsistent. Ein Dump ist konsistent (eine Transaktion),
storage-unabhängig (andere StorageClass, anderer Cluster, neuere PG-Major) und klein.
Preis: Restore-Zeit wächst mit der DB-Größe; Point-in-Time braucht WAL-Archivierung (CNPG/barman), keinen Dump.
Alternative für große DBs: Blueprint-Hooks (CHECKPOINT) um den CSI-Snapshot (Thema 05).

Velero-Vergleich: Pre-Hook pg_dump in emptyDir + Restic, Post-Hook pg_restore – abgelaufene Dumps stapeln sich;
hier räumt die Blueprint-Action delete beim Retire des Restore Points auf.

Lab-Hinweis: Die Nodes im Lab haben ein containerd-AppArmor-Profil, das Signale zwischen PG-Prozessen blockiert →
appArmorProfile: Unconfined im StatefulSet. Auf anderen Nodes weglassen.
<Ocp /> ⚠️ prüfen: Das offizielle postgres-Image will als UID 999 laufen – unter restricted-v2 SCC mit zufälliger UID
startet es nicht ohne Anpassung. Beim Kunden: Red-Hat-Image (registry.redhat.io/rhel9/postgresql-*) oder Operator;
Blueprint dann an Secret-Key und Service-Namen anpassen.
Manifeste: showcase-Repo kasten/postgres-blueprint.
-->
