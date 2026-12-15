---
layout: default
num: '03 · PVC-Daten'
meta: 'Thema 3 · Export & Datamover'
---

<div class="page-label">03 · PVC-Daten</div>

# PVCs findet Kasten <span class="accent">von selbst</span><span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 16px;">

<div class="surface" style="padding: 22px 28px;">
<div class="eyebrow" style="font-size: 16px;">Crash-konsistent reicht</div>
<ul class="tips">
  <li>Statischer Web-Content, Upload-Verzeichnis mit PDFs, nächtliche Reports</li>
  <li>Alles, was nicht gerade geschrieben wird</li>
</ul>
</div>

<div class="surface-accent" style="padding: 22px 28px;">
<div class="eyebrow" style="font-size: 16px;">App-konsistent nötig</div>
<ul class="tips">
  <li>Datenbanken, Queues, Vault – alles mit offenen Transaktionen</li>
  <li>Kanister-Blueprint: Hook oder Dump (<code>pg_dump</code>) – Thema 5, Szenario S3</li>
</ul>
</div>

</div>

<v-clicks>
<ul class="tips" style="margin-top: 22px;">
  <li>An der Policy ändert sich nichts – Voraussetzung: CSI mit Snapshots, Snapshot-CRDs + Controller, VolumeSnapshotClass mit <code>k10.kasten.io/is-snapshot-class: "true"</code></li>
  <li>Export speichert nur belegte Daten (5 von 10 GiB), komprimiert, dedupliziert, ab dem 2. Lauf inkrementell</li>
  <li>Restore legt immer wieder ein PVC in Originalgröße an – kein portables Archiv; wer ein <code>tar</code> braucht, baut einen eigenen Job/Blueprint</li>
</ul>
</v-clicks>

<!--
- Kasten entdeckt alle PVCs im Namespace der App automatisch; die Policy braucht keine Volume-Liste.
- Voraussetzungen (Thema 1, CSI-Snapshots): CSI-Treiber mit Snapshot-Support, external-snapshotter-CRDs
  (snapshot.storage.k8s.io) + Snapshot-Controller, genau eine VolumeSnapshotClass pro Treiber mit der Kasten-Annotation.
  Check: k10tools primer / k10_primer.sh csi -s <sc>.
- CSI-Snapshots sind crash-konsistent: Zustand wie nach Stromausfall. Für Dateien, die nicht gerade geschrieben
  werden, ausreichend. Datenbanken überstehen das meist (WAL/Journal), aber ohne Garantie → Blueprint.
- Platz: Filesystem-Mode-Export liest die Dateien des Klons → nur belegte Blöcke/Dateien, Kopia dedupliziert + komprimiert,
  inkrementell ab dem zweiten Export. Block-Mode: mit CBT nur geänderte Blöcke, ohne CBT ganzes Volume gelesen
  (Folie davor), Speicherbedarf im Repo trotzdem dedupliziert.
- Restore: immer ein neues PVC mit der ursprünglichen Größe (und StorageClass, ggf. per Transform geändert, Thema 8).
  Kein Download als Archiv; Einzeldateien über FileRecoverySession (Thema 7).
-->
