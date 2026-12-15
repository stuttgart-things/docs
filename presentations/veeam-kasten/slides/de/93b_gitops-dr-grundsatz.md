---
layout: default
num: '09 · GitOps & DR'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Grundsatz</div>

# Manifeste aus <span class="accent">Git</span>, Daten aus Kasten<span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:22%">Backup-Art</th><th style="width:43%">Ablauf im DR-Fall</th><th style="width:35%">Kasten-Restore</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Logical (Blueprint)</td><td>Flux/Argo deployt die App mit leerer DB, danach spielt Kasten den Dump ein</td><td><code>dataOnly: true</code> – Blueprint macht <code>pg_restore</code></td></tr>
    <tr><td class="col-aspect">Volume-Snapshot</td><td>Namespace aus Git, HelmRelease <b>suspendiert</b> → Kasten legt PVC mit erwartetem Namen an (<code>data-postgres-0</code>) → resume, Chart übernimmt das PVC</td><td>Filter nur auf das PVC</td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Trotzdem alles mit sichern: Manifeste kosten nichts und helfen, wenn Git selbst weg ist</li>
  <li><b>Nie</b> Manifeste und Daten gleichzeitig aus Kasten restoren – Flux/Argo und Kasten streiten um dieselben Objekte</li>
  <li>Falle: eine leere, frische DB ist für Flux „grün“ – fehlende Daten merkt nur eine eigene Prüfung</li>
  <li>RestoreAction ist ein <b>Ereignis</b>, kein Zustand: nicht dauerhaft in Git – sonst spielt ein Re-Sync alte Daten über aktuelle</li>
</ul>
</v-clicks>

<!--
Grundprinzip: Git ist die Quelle für den Soll-Zustand der Manifeste; Kasten liefert nur, was nicht in Git steht: Daten
(PVC-Inhalte, Dumps). Kasten sichert trotzdem den ganzen Namespace – Restore dann gefiltert.

Logical Backup (Blueprint, Szenario S3): App aus Git starten (leere DB, Schema ggf. von der App), dann RestoreAction mit
dataOnly: true → Kanister-Restore-Phase spielt den Dump per pg_restore/psql ein.
Im Testcluster geprüft (K10 9.0.12, 2026-12-15): dataOnly mit reinem Blueprint-Backup (PVC per Filter ausgeschlossen) funktioniert – Kasten startet den
Workload neu, die restore-Action des Blueprints spielt den Dump ein (gelöschte Tabelle wieder da).

Volume-Snapshot: Kasten befüllt kein bestehendes PVC – es legt eins aus dem Snapshot/Export an (bzw. löscht und erstellt
neu bei dataOnly, Docs: "Data-Only Restore follows delete and restore from backup approach for the PVCs").
Weg 1: HelmRelease suspendieren (flux suspend helmrelease), PVC per RestoreAction mit includeResources-Filter auf
persistentvolumeclaims/data-postgres-0 anlegen lassen, flux resume → StatefulSet bindet über volumeClaimTemplates
an das vorhandene PVC (Name muss exakt passen: <template>-<sts>-<ordinal>).
Weg 2: App läuft schon, dataOnly: true – Kasten skaliert Workloads, ersetzt PVCs; Flux/Argo während dessen suspendieren,
damit sie Replicas nicht zurückdrehen.

Falle „grün, aber leer“: Health-Checks prüfen Pods/Ready, nicht Inhalte → Verifikations-Job (Thema 10, Restore-Tests).
RestoreAction in Git: Flux/Argo würden sie bei Drift erneut anlegen bzw. mit prune löschen/neu erzeugen → nur im
DR-Fall gezielt aktivieren (nächste Folien).
-->
