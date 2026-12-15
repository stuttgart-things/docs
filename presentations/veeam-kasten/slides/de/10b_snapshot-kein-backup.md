---
layout: default
num: '01 · Snapshot ≠ Backup'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Snapshot ≠ Backup</div>

# Ein Snapshot ist <span class="accent">kein</span> Backup<span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:20%">Stufe</th><th style="width:28%">Wo liegt es?</th><th style="width:26%">Weg, wenn …</th><th style="width:26%">UI / Action</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Snapshot (PVC)</td><td>CSI-Snapshot auf <b>demselben</b> Storage wie die Daten</td><td>Storage-Ausfall, Array weg</td><td>„Snapshot“ · <code>BackupAction</code></td></tr>
    <tr><td class="col-aspect">Snapshot (ohne PVC)</td><td>Nur Manifeste im Kasten-Katalog – <b>im Cluster</b></td><td>Cluster- oder Kasten-Verlust</td><td>„Snapshot“ · <code>BackupAction</code></td></tr>
    <tr><td class="col-aspect">Export</td><td>Kopia-Repository im Location Profile (S3, NFS, VBR)</td><td>Bucket gelöscht – darum immutable (Thema 2)</td><td>„Export“ · <code>ExportAction</code></td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Jede Policy bekommt eine <code>export</code>-Action auf ein Location Profile – erst dann ist es ein Backup</li>
  <li>Der Export ist kein JSON im Bucket: verschlüsselt, dedupliziert, inkrementell – lesen und zurückspielen kann nur Kasten</li>
  <li>Erste Frage im Bestand: <code>kubectl get exportactions.actions.kio.kasten.io -A</code> – leer heißt: es gibt kein Backup</li>
</ul>
</v-clicks>

<!--
Kernbotschaft des ganzen Workshops. Typisches Muster in gewachsenen Installationen: im Dashboard wird
„Snapshot“ geklickt oder eine Policy ohne Export angelegt → es entstehen nur BackupActions und lokale Restore Points.

- CSI-Snapshots sind Copy-on-Write-Referenzen im selben Storage-System (Array, Ceph-Pool, vSAN-Datastore).
  Fällt der Storage aus oder wird das Volume samt Snapshots gelöscht, ist alles weg.
- Ohne PVC (nur Deployments, ConfigMaps, Services …) besteht der „Snapshot“ nur aus den Manifesten im
  Kasten-Katalog (PVC catalog-pv-claim im Namespace kasten-io). Cluster weg → Katalog weg → Restore Points weg.
  Gegenmittel für den Katalog selbst: Kasten DR (Thema 9).
- Export (docs.kasten.io 9.0.12, usage/protect): Metadaten + Volume-Daten ins Location Profile; Format ist ein
  Kopia-Repository (Content-addressed, dedupliziert, komprimiert, verschlüsselt mit dem Kasten-Passkey).
  Im Bucket sieht man nur Pack-Dateien – kein Plain-YAML, kein tar. Restore nur über Kasten (auch auf anderem Cluster per Import).
- Prüfen: kubectl get exportactions -A (actions.kio.kasten.io) – keine Einträge = es wurde nie exportiert.
  Dashboard: Policies ohne Export-Symbol.
-->
