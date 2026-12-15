---
layout: default
num: '03 · Export-Mechanik'
meta: 'Thema 3 · Export & Datamover'
---

<div class="page-label">03 · Export-Mechanik</div>

# Vom Snapshot zum <span class="accent">Backup</span><span class="dot">.</span>

```mermaid
flowchart LR
  P[PVC] -->|Backup| S[CSI VolumeSnapshot]
  S -->|Klon| C[temporärer PVC<br/>Export-StorageClass]
  C -->|mount| D[Datamover-Pod]
  S -. Block-Mode via Provider-API .-> D
  D -->|dedupe · compress · encrypt| R[(Repository<br/>Location Profile)]
```

<v-clicks>
<ul class="tips">
  <li><code>volumeMode: Filesystem</code> → Klon mounten, clientseitig deduplizieren · <code>Block</code> → Blockebene, mit CBT nur geänderte Blöcke</li>
  <li>Jeder Export provisioniert temporäre PVCs: Quell-StorageClass mit <code>reclaimPolicy: Retain</code> ⇒ Klone bleiben im Storage liegen</li>
  <li>Das Repository gehört exklusiv K10 – nie selbst im Bucket aufräumen, kopieren oder „reparieren“</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (usage/protect, api/actions, install/storage):
- Export = Metadaten der App + Snapshot-Daten; Ziel Object Storage, NFS/SMB File Storage oder Veeam Repository.
- Mechanismus pro Volume nach volumeMode: Filesystem Mode Export (Klon des PV aus dem Snapshot, im temporären Pod
  gemountet; dedupliziert, komprimiert, verschlüsselt, lädt hoch) bzw. Block Mode Export (Blockebene; mit CBT
  inkrementell ohne clientseitiges Fingerprinting, ohne CBT wird das ganze Volume gelesen; nutzt Provider-APIs
  zum Lesen, sonst Klon im Block-Mode). Filesystem-Volumes können per Block-Mode exportiert werden (Annotation, Thema 1).
- Block-Mode-Exporte nach Object Storage/NFS: periodische Compaction synthetisiert neue Full-Backups aus der
  Incremental-Kette (nur Referenzen, kein Upload).
- api/actions "Configuring Alternate Export StorageClass": temporäre PVCs nutzen per Default die Quell-StorageClass;
  bei reclaimPolicy: Retain können die Klone nicht automatisch im Storage aufgeräumt werden.
- Warnung usage/protect: Repositories werden exklusiv von K10 verwaltet; jeder manuelle Zugriff ist unsupported und
  kann Restore Points zerstören.
- VBR als Ziel: ein Datamover-Pod pro Export lädt alle Volumes hoch; Block-Mode Pflicht.

Nicht auf der Folie, aber gute Frage fürs Publikum: Wo laufen die temporären Pods/PVCs, wie viele parallel?
→ Im Testcluster geprüft (K10 9.0.12, 2026-12-15): temporäre Pods (copy-vol-data-*, data-mover-svc-*, create-repo-*, repo-access-*) und das Klon-PVC
  (kanister-pvc-*, StorageClass der Quelle) laufen in kasten-io, nicht im App-Namespace. Live: `kubectl get pvc,pod -n kasten-io -w`.
-->
